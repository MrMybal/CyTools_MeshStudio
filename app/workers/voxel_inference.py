"""Adapt the pinned Pixal3D and Microsoft entry points inside a disposable worker."""
import json
import math
import os
from pathlib import Path


def prepare_views(params, directory):
    """Match the explicit imported images to the camera list. Never follow paths from JSON."""
    path = Path(params['transforms'])
    if path.stat().st_size > 4 * 1024 ** 2:
        raise ValueError('Camera JSON is too large.')
    metadata = json.loads(path.read_text('utf-8-sig'))
    images = params['images']
    count = params['num_views'] or len(images)
    frames = metadata.get('frames') if isinstance(metadata, dict) else None
    if not isinstance(frames, list) or not 2 <= count <= len(images) or count > len(frames):
        raise ValueError('Provide a camera frame for every selected view.')
    if not params['num_views'] and len(frames) != len(images):
        raise ValueError('The camera and image counts differ.')
    scale = float(metadata.get('mesh_scale', 1))
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError('Invalid mesh scale.')
    clean = []
    for index, frame in enumerate(frames[:count]):
        matrix = frame.get('transform_matrix') if isinstance(frame, dict) else None
        if not (isinstance(matrix, list) and len(matrix) == 4 and
                all(isinstance(row, list) and len(row) == 4 and
                    all(isinstance(v, (int, float)) and math.isfinite(v) for v in row) for row in matrix)
                and any(row[3] for row in matrix[:3])):
            raise ValueError(f'Invalid 4x4 camera pose for view {index + 1}.')
        fov = float(frame.get('camera_angle_x', metadata.get('camera_angle_x', 0)))
        if not 0 < fov < math.pi:
            raise ValueError(f'Invalid camera_angle_x for view {index + 1}.')
        clean.append(dict(file_path=str(Path(images[index]).resolve()), transform_matrix=matrix, camera_angle_x=fov))
    (directory / 'transforms.json').write_text(json.dumps(dict(frames=clean, mesh_scale=scale)), 'utf-8')


class OfflineMatting:
    """Replace the upstream remote-code loader with the official local ONNX export."""
    def __init__(self, path):
        self.path = path
        self.session = None

    def to(self, device):
        return self  # ONNX handles only matting and runs on CPU.

    def cpu(self):
        return self

    def __call__(self, image):
        if not self.path:
            from _protocol import WorkerError
            raise WorkerError('AccessRequired', 'Use a transparent cut-out or import rmbg2-onnx from '
                              'https://huggingface.co/briaai/RMBG-2.0', recoverable=True)
        import numpy as np
        import onnxruntime as ort
        from PIL import Image

        if self.session is None:
            self.session = ort.InferenceSession(str(self.path / 'onnx/model.onnx'), providers=['CPUExecutionProvider'])
        rgb = np.asarray(image.convert('RGB').resize((1024, 1024)), dtype=np.float32) / 255.
        rgb = (rgb - np.array([.485, .456, .406])) / np.array([.229, .224, .225])
        batch = rgb.transpose(2, 0, 1)[None].astype('float32')
        mask = self.session.run(None, {self.session.get_inputs()[0].name: batch})[0].squeeze()
        if mask.min() < 0 or mask.max() > 1:
            mask = 1 / (1 + np.exp(-np.clip(mask, -40, 40)))
        result = image.convert('RGBA')
        result.putalpha(Image.fromarray((mask * 255).astype('uint8')).resize(image.size))
        return result


def bind_models(package, models, root):
    """Redirect the external decoder references without changing either model tree."""
    load = package.models.from_pretrained

    def local_checkpoint(path, **kwargs):
        reference = Path(path)
        relative = reference.relative_to(root) if reference.is_absolute() else reference
        if '..' in relative.parts:
            raise ValueError('Invalid checkpoint path.')
        path = root / relative
        if relative.parts[:2] == ('microsoft', 'TRELLIS-image-large'):
            path = models['trellis-image-large'].joinpath(*relative.parts[2:])
        elif 'pixal3d-decoders' in models and '_dec_' in relative.name:
            path = models['pixal3d-decoders'] / relative
        return load(str(path), **kwargs)

    package.models.from_pretrained = local_checkpoint
    package.pipelines.rembg.BiRefNet = lambda **kwargs: OfflineMatting(models.get('rmbg2-onnx'))


def pixal(params, models, out, reporter):
    multi = 'images' in params
    if multi:
        prepare_views(params, Path.cwd())
        import inference_mv as api
    else:
        import inference as api
    import pixal3d
    import torch
    from pixal3d.trainers.flow_matching.mixins.image_conditioned_proj import DinoV3ProjFeatureExtractor
    from src.model.naf import NAF

    root = models['pixal3d-mv' if multi else 'pixal3d']
    bind_models(pixal3d, models, root)
    os.environ['FLEX_GEMM_AUTOTUNE_CACHE_PATH'] = str(Path.cwd() / 'autotune.json')
    for config in api.IMAGE_COND_CONFIGS.values():
        config['model_name'] = str(models['dinov3-vitl16'])

    def local_naf(extractor):
        if extractor.naf_model is None:
            model = NAF()
            model.load_state_dict(torch.load(models['naf'] / 'naf_release.pth', map_location='cpu', weights_only=True))
            extractor.naf_model = model.to(next(extractor.model.parameters()).device).eval().requires_grad_(False)

    DinoV3ProjFeatureExtractor._load_naf = local_naf
    options = dict(params)
    options.pop('gpu')
    if multi:
        options.pop('images')
        options.pop('transforms')
        options['num_views'] = params['num_views'] or None
        options['views_dir'] = str(Path.cwd())
    else:
        options['image_path'] = options.pop('image')
        if not params['manual_fov']:
            from functools import partial
            api.load_moge_model = partial(api.load_moge_model, model_name=str(models['moge-2-vitl'] / 'model.pt'))
    path = out / 'pixal3d.glb'
    reporter.progress(20, 'Generating', 'Pixal3D')
    api.run_inference(output_path=str(path), model_path=str(root), **options)
    return {'file': str(path)}


def sampler(params, prefix):
    return {key: params[prefix + '_' + ('sampling_steps' if key == 'steps' else key)]
            for key in ('steps', 'guidance_strength', 'guidance_rescale', 'rescale_t')}


def trellis(params, models, out, reporter):
    import o_voxel
    import trellis2
    from PIL import Image
    from trellis2.pipelines import Trellis2ImageTo3DPipeline
    from trellis2.modules import image_feature_extractor as features

    root = models['trellis2-microsoft']
    bind_models(trellis2, models, root)
    encoder = features.DinoV3FeatureExtractor
    features.DinoV3FeatureExtractor = lambda **kw: encoder(**{**kw, 'model_name': str(models['dinov3-vitl16'])})
    pipe = Trellis2ImageTo3DPipeline.from_pretrained(str(root))
    pipe.low_vram = params['low_vram']
    pipe.cuda()
    reporter.progress(30, 'Generating', 'TRELLIS.2')
    with Image.open(params['image']) as image:
        meshes, latent = pipe.run(image, seed=params['seed'], max_num_tokens=params['max_num_tokens'],
                                  pipeline_type=params['pipeline_type'], return_latent=True,
                                  sparse_structure_sampler_params=sampler(params, 'ss'),
                                  shape_slat_sampler_params=sampler(params, 'shape_slat'),
                                  tex_slat_sampler_params=sampler(params, 'tex_slat'))
    mesh = meshes[0]
    reporter.progress(85, 'Exporting', 'GLB')
    mesh.simplify(16777216)
    glb = o_voxel.postprocess.to_glb(
        vertices=mesh.vertices, faces=mesh.faces, attr_volume=mesh.attrs, coords=mesh.coords,
        attr_layout=mesh.layout, voxel_size=mesh.voxel_size, aabb=[[-.5] * 3, [.5] * 3],
        decimation_target=params['target_faces'], texture_size=params['texture_size'],
        remesh=params['remesh'], remesh_band=1, remesh_project=0)
    path = out / 'trellis2.glb'
    glb.export(str(path))
    return {'file': str(path), 'grid_resolution': int(latent[2])}
