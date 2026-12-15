"""One request per process. Imports of upstream CUDA and model code stay here."""
import json
import os
from pathlib import Path

from _protocol import WorkerError, isolate_native_output, serve

isolate_native_output()


def idol(params, models, out, reporter):
    from idol.pipeline import IdolPipeline
    from plyfile import PlyData

    pipeline = IdolPipeline.from_pretrained(
        str(models['idol']), device=params['device'], optimize=params['optimize'],
        dinov3_dtype=params['dinov3_dtype'],
        image_encoders={'dinov3': str(models['dinov3-vith16plus']), 'flux2_vae': str(models['flux2-vae'])})
    reporter.progress(35, 'Sampling', 'Idol')
    prediction = pipeline(params['image'], mode=params['mode'], crop_margin=params['crop_margin'] or None,
                          seed=params['seed'], steps=params['steps'], cfg_strength=params['cfg_strength'],
                          rescale_t=params['rescale_t'], num_gaussians=params['num_gaussians'])
    ply, camera, prepared = out / 'idol.ply', out / 'camera.json', out / 'input.png'
    prediction.gaussian.save_ply(str(ply))
    prediction.preprocessed_image.save(prepared)
    camera.write_text(json.dumps(prediction.camera, indent=2, allow_nan=False), 'utf-8')
    vertices = PlyData.read(str(ply))['vertex']
    if vertices.count != params['num_gaussians'] or 'opacity' not in vertices.data.dtype.names:
        raise WorkerError('InvalidOutput', 'Unexpected Gaussian PLY layout or count.')
    return dict(file=str(ply), camera_file=str(camera), prepared_file=str(prepared), gaussians=vertices.count)


def run(request, reporter):
    params = request['parameters']
    models = {k: Path(v) for k, v in request['models'].items()}
    output = Path(request['output'])
    operation = request['op']
    device = params.get('device', 'cuda')
    os.environ['ATTN_BACKEND'] = 'xformers' if operation.endswith('trellis2') else 'sdpa'
    os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'
    reporter.progress(4, 'Loading', operation)
    import torch

    if device == 'cuda' and not torch.cuda.is_available():
        raise WorkerError('MissingGPU', f'CUDA device {params["gpu"]} is unavailable.', recoverable=True)
    reporter.progress(10, 'Loading', device)
    if operation == 'image_to_gaussians_idol':
        result = idol(params, models, output, reporter)
    elif operation == 'texture_mesh_materialanything':
        from material_inference import generate
        result = generate(params, models, output, reporter)
    else:
        from voxel_inference import pixal, trellis
        generate = trellis if operation == 'image_to_mesh_trellis2' else pixal
        result = generate(params, models, output, reporter)
    if operation != 'image_to_gaussians_idol':
        from mesh_viewer import load_scene
        scene = load_scene(result['file'])
        if not any(len(getattr(mesh, 'faces', ())) for mesh in scene.geometry.values()):
            raise WorkerError('InvalidOutput', 'The exported GLB contains no faces.')
    reporter.progress(100, 'Done')
    return dict(result, seed=params['seed'], device='cpu' if device == 'cpu' else f'cuda:{params["gpu"]}')


if __name__ == '__main__':
    raise SystemExit(serve({op: run for op in ('image_to_gaussians_idol', 'texture_mesh_materialanything',
                                               'image_to_mesh_pixal3d', 'views_to_mesh_pixal3d',
                                               'image_to_mesh_trellis2')}))
