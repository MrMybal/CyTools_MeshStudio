"""Material Anything's inference script, without its optional Blender turntable."""
from pathlib import Path
import runpy
import sys


def prepare_mesh(params, folder):
    import numpy as np
    import trimesh
    from PIL import Image

    # Only use geometry and UVs from OBJ. Never dereference an untrusted mtllib.
    source = Path(params['mesh_file'])
    if source.suffix.lower() == '.obj':
        scene = trimesh.load_scene(source, process=False, skip_materials=True, allow_remote=False)
    else:
        from mesh_viewer import load_scene
        scene = load_scene(source)
    if len(scene.graph.nodes_geometry) != 1:
        raise ValueError('Material Anything needs one mesh with a single UV atlas.')
    transform, name = scene.graph[scene.graph.nodes_geometry[0]]
    mesh = scene.geometry[name].copy()
    mesh.apply_transform(transform)
    uv = getattr(mesh.visual, 'uv', None)
    if (uv is None or not len(mesh.faces) or not np.isfinite(uv).all() or
            not np.isfinite(mesh.vertices).all() or mesh.extents.max() <= 0):
        raise ValueError('Missing or invalid UVs. Run uv_unwrap before Material Anything.')
    if np.min(uv) < -1e-5 or np.max(uv) > 1.00001:
        raise ValueError('Pack the UVs into one 0–1 atlas before generating materials.')
    material = getattr(mesh.visual, 'material', None)
    texture = getattr(material, 'baseColorTexture', None)
    if params.get('texture'):
        with Image.open(params['texture']) as override:
            texture = override.convert('RGB')
    if texture is None:
        texture = Image.new('RGB', (1024, 1024), 'white')
    folder.mkdir(exist_ok=True)
    texture = texture.convert('RGB')
    texture.save(folder / 'texture_kd.png')
    # Rebuild a self-contained OBJ/MTL with fixed local names for PyTorch3D.
    mesh.visual = trimesh.visual.TextureVisuals(uv=uv, image=texture)
    mesh.export(str(folder / 'mesh.obj'), include_normals=False, include_texture=True)
    return mesh


def export_material(mesh, material_dir, out):
    import trimesh
    from PIL import Image

    result, maps = {}, {}
    for key, name in [('base_color', 'albedo'), ('roughness', 'roughness'),
                      ('metallic', 'metallic'), ('bump', 'bump')]:
        with Image.open(material_dir / f'final_{name}_after.png') as image:
            maps[key] = image.convert('RGB' if key in ('base_color', 'bump') else 'L')
        target = out / (name + '.png')
        maps[key].save(target)
        result[key + '_file'] = str(target)
    size = maps['base_color'].size
    if len({m.size for m in maps.values()}) != 1:
        raise ValueError('Material Anything returned inconsistent texture sizes.')
    packed = Image.merge('RGB', [Image.new('L', size, 255), maps['roughness'], maps['metallic']])
    # Keep bump separate. A height map is not a tangent-space normal map.
    mesh.visual.material = trimesh.visual.material.PBRMaterial(
        baseColorTexture=maps['base_color'], metallicRoughnessTexture=packed,
        roughnessFactor=1., metallicFactor=1.)
    target = out / 'material.glb'
    mesh.export(str(target))
    return dict(result, file=str(target))


def run_pipeline(params, models, folder, work):
    import torch
    from omegaconf import OmegaConf
    from models.ControlNet import gradio_depth2image as depth
    from ldm.util import instantiate_from_config

    # Upstream hardcodes both paths relative to its checkout. Keep weights in their
    # persistent roots and use its original ControlNet architecture and sampler.
    def create_model(config_path):
        config = OmegaConf.load(config_path)
        config.model.params.cond_stage_config.params = {'version': str(models['clip-vit-large-patch14'])}
        return instantiate_from_config(config.model).cpu()

    def load_depth(_path):
        state = torch.load(models['controlnet-depth'] / 'models/control_sd15_depth.pth',
                           map_location='cpu', weights_only=True)
        return state.get('state_dict', state)

    depth.create_model = create_model
    depth.load_state_dict = load_depth
    script = Path(depth.__file__).resolve().parents[2] / 'scripts/generate_texture_pbr_3d.py'
    argv = [str(script), '--input_dir', str(folder), '--output_dir', str(work),
            '--obj_name', 'mesh', '--obj_file', 'mesh.obj', '--image2materials_model',
            str(models['material-estimator']), '--uvrefine_model', str(models['material-refiner']),
            '--num_viewpoints', '36', '--viewpoint_mode', 'predefined', '--use_principle',
            '--use_objaverse', '--device', '2080', '--update_steps', '0']
    for key in ('prompt', 'a_prompt', 'n_prompt', 'ddim_steps', 'guidance_scale', 'new_strength',
                'update_strength', 'view_threshold', 'blend', 'eta', 'dist', 'seed'):
        argv.append(f'--{key}={params[key]}')
    for key in ('no_repaint', 'no_update', 'add_view_to_prompt', 'smooth_mask'):
        if params[key]:
            argv.append('--' + key)
    original = sys.argv
    try:
        sys.argv = argv
        runpy.run_path(str(script), run_name='__main__')
    finally:
        sys.argv = original


def generate(params, models, out, reporter):
    folder, work = Path.cwd() / 'input', Path.cwd() / 'prediction'
    mesh = prepare_mesh(params, folder)
    reporter.progress(20, 'Generating', 'Material Anything')
    run_pipeline(params, models, folder, work)
    reporter.progress(92, 'Exporting', 'GLB + PBR')
    return export_material(mesh, work / 'generate/material', out)
