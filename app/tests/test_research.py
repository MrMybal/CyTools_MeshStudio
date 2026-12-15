"""Weight-free contract, worker, camera, model and output tests."""
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

from cytools_core import CyToolError, validate_parameters
from gaussian_viewer import read_idol
from meshstudio.backends.registry import get
from meshstudio.operations import maintenance, research
from meshstudio.workflow.model import INPUT_FIELD
from scripts.install_model import check_pinned, gdrive, http_download
from shared_models import MeshAssets
from tool import create_runtime
from workers.material_inference import export_material, prepare_mesh
from workers.voxel_inference import bind_models, pixal, prepare_views, sampler, trellis

OPS = {op['id']: op for op in json.loads((APP / 'CyTool.json').read_text('utf-8'))['operations']}
IDOL = 'image_to_gaussians_idol'


class Contracts(unittest.TestCase):
    def test_routes_and_models(self):
        plans = maintenance.install_plans()
        for key, fields in research.INPUT_FIELDS.items():
            spec = OPS[key]
            self.assertIn(INPUT_FIELD[key], fields)
            self.assertFalse(spec['x-cy-validation']['inferenceTested'])
            backend = get(spec['supportedBackends'][0])
            self.assertTrue(backend.worker_script().is_file())
            self.assertIn(backend.engine, OPS['install_engine']['inputSchema']['properties']['engine']['enum'])
            for model in backend.models:
                plan = plans[model]
                row = next(m for m in maintenance.catalogue()['models'] if m['id'] == model)
                self.assertEqual({name for name, _ in maintenance.plan_files(plan)},
                                 {entry['path'] for entry in row['verify']})
                self.assertEqual(row['source']['gated'], all(i['kind'] == 'manual' for i in plan['items']))
                self.assertTrue(all(i['sha256'] for i in row['verify'] if i['sizeBytes'] > 10000000))

    def test_no_hidden_paths_and_no_invalid_sampling(self):
        schema = OPS[IDOL]['inputSchema']
        for field in ('clientId', 'model_path', 'weights', 'token', 'output'):
            with self.assertRaises(CyToolError):
                validate_parameters({'image': 'photo.png', field: 'test'}, schema)
        self.assertEqual(research.estimate({}, {'device': 'cpu'})['vramBytes'], {})
        self.assertGreater(research.estimate({}, {'num_gaussians': 524288})['vramBytes']['auto'], 0)

    def test_gpu_reservation_matches_selected_device(self):
        caps = {'vramBytes': {'0': 18000, '1': 12000}}
        resource = {'vramBytes': {'auto': 16000}}
        self.assertEqual(research.reservation(resource, {'gpu': 1}, caps)['vramBytes'], {'1': 12000})
        self.assertEqual(research.reservation(resource, {'gpu': 0}, caps)['vramBytes'], {'0': 16000})
        with self.assertRaises(CyToolError):
            research.reservation(resource, {'gpu': 2}, caps)
        self.assertEqual(research.reservation(resource, {'device': 'cpu'}, {})['vramBytes'], {})

    def test_independent_checkpoint_sets(self):
        backend = get('pixal3d')
        mv = research.required_models(backend, {'images': []})
        single = research.required_models(backend, {'manual_fov': 0.3})
        self.assertEqual(mv - single, {'pixal3d-mv'})
        self.assertEqual(single - mv, {'pixal3d'})
        self.assertIn('moge-2-vitl', research.required_models(backend, {}))
        self.assertIn('pixal3d-decoders', mv)
        self.assertNotIn('rmbg2-onnx', single)
        self.assertNotIn('trellis2-4b', get('trellis2').models)
        self.assertIn('trellis2-4b', get('trellis').models)

    def test_sampler_defaults(self):
        props = OPS['image_to_mesh_trellis2']['inputSchema']['properties']
        defaults = {k: v['default'] for k, v in props.items() if 'default' in v}
        self.assertEqual(sampler(defaults, 'tex_slat'), {'steps': 12, 'guidance_strength': 1.,
                                                        'guidance_rescale': 0., 'rescale_t': 3.})

    def test_unavailable_hub_and_absent_model_are_distinct(self):
        assets = MeshAssets()
        with patch('cytools_core.model_assets.ModelAssets.verdict', return_value={'status': 'unavailable'}) as check:
            for _ in range(5):
                self.assertEqual(assets.verdict({})['status'], 'unavailable')
            self.assertEqual(check.call_count, 1)
        with patch('cytools_core.model_assets.ModelAssets.verdict', return_value={'status': 'missing'}) as check:
            assets.retry_at = 0
            self.assertEqual(assets.verdict({})['status'], 'missing')
            self.assertFalse(assets.unavailable)


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def test_resumed_config_checks_before_replace(self):
        target = self.root / 'config.json'
        target.write_bytes(b'old')
        partial = self.root / 'config.json.partial'
        digest = hashlib.sha1(b'blob 2\0{}').hexdigest()
        partial.write_bytes(b'[]')
        with self.assertRaisesRegex(ValueError, 'Git blob'):
            http_download('https://example.invalid/config.json', target, size=2, git_blob=digest)
        self.assertEqual(target.read_bytes(), b'old')
        self.assertFalse(partial.exists())
        partial.write_bytes(b'{}')
        http_download('https://example.invalid/config.json', target, size=2, git_blob=digest)
        self.assertEqual(target.read_bytes(), b'{}')

    def test_legacy_drive_download(self):
        target = self.root / 'existing_engine.bin'
        drive = Mock()
        drive.download.side_effect = lambda **kw: Path(kw['output']).write_bytes(bytes(1024))
        with patch.dict(sys.modules, gdown=drive):
            self.assertEqual(gdrive('fixture', target), target)
        self.assertEqual(target.stat().st_size, 1024)

    def test_small_gated_config(self):
        target = self.root / 'config.json'
        target.write_bytes(b'{}')
        expected = {'size': 2, 'gitBlob': hashlib.sha1(b'blob 2\0{}').hexdigest()}
        check_pinned(target, expected)
        target.write_bytes(b'[]')
        with self.assertRaises(ValueError):
            check_pinned(target, expected)

    def test_camera_order_and_path_privacy(self):
        document = self.root / 'original.json'
        frame = {'file_path': '../../outside.png', 'camera_angle_x': .6,
                 'transform_matrix': [[1, 0, 0, 0], [0, 1, 0, -2], [0, 0, 1, 0], [0, 0, 0, 1]]}
        document.write_text(json.dumps({'frames': [frame, frame]}))
        params = dict(images=[str(self.root / name) for name in ('b.png', 'a.png')],
                      transforms=str(document), num_views=0)
        prepare_views(params, self.root)
        clean = json.loads((self.root / 'transforms.json').read_text())
        self.assertEqual([f['file_path'] for f in clean['frames']], params['images'])
        frame['camera_angle_x'] = 7
        document.write_text(json.dumps({'frames': [frame, frame]}))
        with self.assertRaises(ValueError):
            prepare_views(params, self.root)

    def test_pinned_loaders_use_external_roots(self):
        module = Mock()
        load = module.models.from_pretrained
        models = {'pixal3d-decoders': self.root / 'decoders', 'trellis-image-large': self.root / 'sparse'}
        bind_models(module, models, self.root / 'pipeline')
        module.models.from_pretrained('microsoft/TRELLIS-image-large/ckpts/ss_dec_conv3d')
        load.assert_called_with(str(self.root / 'sparse/ckpts/ss_dec_conv3d'))
        module.models.from_pretrained(str(self.root / 'pipeline/ckpts/tex_dec_next'))
        load.assert_called_with(str(self.root / 'decoders/ckpts/tex_dec_next'))
        with self.assertRaises(ValueError):
            module.models.from_pretrained('../untrusted')

    def test_pixal_options_and_models(self):
        api = Mock()
        api.IMAGE_COND_CONFIGS = {'ss': {}}
        modules = {'inference': api, 'pixal3d': Mock(), 'torch': Mock(), 'src.model.naf': Mock(),
                   'pixal3d.trainers.flow_matching.mixins.image_conditioned_proj': Mock()}
        models = {k: self.root / k for k in get('pixal3d').models}
        props = OPS['image_to_mesh_pixal3d']['inputSchema']['properties']
        params = {k: v['default'] for k, v in props.items() if 'default' in v}
        params.update(image='photo.png', manual_fov=.4, gpu=1, resolution=1536, ss_sampling_steps=22)
        with patch.dict(sys.modules, modules), patch.dict(os.environ, {}):
            pixal(params, models, self.root, Mock())
        arguments = api.run_inference.call_args.kwargs
        self.assertNotIn('gpu', arguments)
        self.assertEqual(arguments['image_path'], 'photo.png')
        self.assertEqual(arguments['resolution'], 1536)
        self.assertEqual(arguments['ss_sampling_steps'], 22)
        self.assertEqual(arguments['model_path'], str(models['pixal3d']))
        self.assertEqual(api.IMAGE_COND_CONFIGS['ss']['model_name'], str(models['dinov3-vitl16']))

    def test_microsoft_route(self):
        from PIL import Image
        source = self.root / 'example.png'
        Image.new('RGBA', (16, 16)).save(source)
        api, exporter = Mock(), Mock()
        pipe = api.Trellis2ImageTo3DPipeline.from_pretrained.return_value
        pipe.run.return_value = ([Mock()], (None, None, 1024))
        models = {k: self.root / k for k in get('trellis2').models}
        props = OPS['image_to_mesh_trellis2']['inputSchema']['properties']
        params = {k: v['default'] for k, v in props.items() if 'default' in v}
        params.update(image=str(source), target_faces=65000, texture_size=4096)
        with patch.dict(sys.modules, {'trellis2': Mock(), 'trellis2.pipelines': api,
                                     'trellis2.modules': Mock(), 'o_voxel': exporter}):
            result = trellis(params, models, self.root, Mock())
        self.assertEqual(result['grid_resolution'], 1024)
        self.assertEqual(pipe.run.call_args.kwargs['pipeline_type'], params['pipeline_type'])
        kwargs = exporter.postprocess.to_glb.call_args.kwargs
        self.assertEqual((kwargs['texture_size'], kwargs['decimation_target']), (4096, 65000))

    def test_ply_payload_validation(self):
        target = self.root / 'object.ply'
        names = 'x y z nx ny nz f_dc_0 f_dc_1 f_dc_2 opacity scale_0 scale_1 scale_2 rot_0 rot_1 rot_2 rot_3'
        header = 'ply\nformat binary_little_endian 1.0\nelement vertex 1\n'
        header += ''.join('property float ' + n + '\n' for n in names.split()) + 'end_header\n'
        target.write_bytes(header.encode() + struct.pack('<17f', *([0] * 13 + [1, 0, 0, 0])))
        self.assertEqual(read_idol(target).shape, (1, 17))
        target.write_bytes(header.encode())
        with self.assertRaises(ValueError):
            read_idol(target)

    def test_pbr_roundtrip(self):
        from PIL import Image
        from mesh_viewer import load_scene

        obj = self.root / 'triangle.obj'
        obj.write_text('v 0 0 0\nv 1 0 0\nv 0 1 0\nvt 0 0\nvt 1 0\nvt 0 1\nf 1/1 2/2 3/3\n')
        mesh = prepare_mesh({'mesh_file': str(obj)}, self.root / 'input')
        for channel, value in [('albedo', 12), ('metallic', 51), ('roughness', 103), ('bump', 28)]:
            Image.new('L', (8, 8), value).save(self.root / f'final_{channel}_after.png')
        result = export_material(mesh, self.root, self.root)
        self.assertTrue(all(Path(path).is_file() for path in result.values()))
        material = next(iter(load_scene(result['file']).geometry.values())).visual.material
        self.assertEqual(material.metallicRoughnessTexture.getpixel((0, 0))[:3], (255, 103, 51))
        self.assertIsNone(material.normalTexture)

    def test_invalid_input_and_real_worker_lifecycle(self):
        # Exercise the actual SDK, protocol, CPU device selection and cancellation.
        # Only the model and its tensor dependencies are replaced by test doubles.
        from PIL import Image
        source = self.root / 'external.png'
        Image.new('RGB', (8, 8), 'green').save(source)
        (self.root / 'torch.py').write_text('')
        (self.root / 'plyfile.py').write_text("""
from types import SimpleNamespace as NS
class PlyData:
    @staticmethod
    def read(path):
        return {'vertex': NS(count=32768, data=NS(dtype=NS(names=['opacity'])))}
""")
        (self.root / 'idol').mkdir()
        (self.root / 'idol/__init__.py').write_text('')
        (self.root / 'idol/pipeline.py').write_text("""
import os, time
from pathlib import Path
from types import SimpleNamespace as NS
from PIL import Image
class IdolPipeline:
    @classmethod
    def from_pretrained(cls, root, **kwargs):
        assert kwargs['device'] == 'cpu' and os.environ['CUDA_VISIBLE_DEVICES'] == ''
        assert kwargs['image_encoders']['dinov3'] == root
        return cls()
    def __call__(self, path, **kwargs):
        if kwargs['seed'] == 7:
            time.sleep(120)
        return NS(camera={'path':path}, preprocessed_image=Image.open(path),
                  gaussian=NS(save_ply=lambda dest: Path(dest).write_bytes(b'fixture')))
""")
        env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(self.root), str(APP)]))
        with create_runtime(self.root / 'jobs') as runtime, \
                patch.object(research.engines, 'require', return_value={'python': sys.executable}), \
                patch.object(research.engines, 'worker_environment', return_value=env), \
                patch.object(research, 'resolve_models', return_value={k: str(self.root) for k in get('idol').models}):
            actor = runtime.authenticate(runtime.create_client('test')['token'])
            session = runtime.create_session(actor)['sessionId']
            params = {'image': str(source), 'device': 'cpu', 'num_gaussians': 32768, 'seed': 42}
            bad = runtime.submit(actor, session, IDOL, dict(params, num_gaussians=32769))
            self.assertEqual(runtime.wait(actor, bad['jobId'])['error']['code'], 'InvalidParameters')
            job = runtime.submit(actor, session, IDOL, params)
            result = runtime.wait(actor, job['jobId'])
            self.assertEqual(result['state'], 'Completed', result.get('error'))
            self.assertEqual(result['outputs']['device'], 'cpu')
            camera = Path(result['outputs']['camera_file'])
            imported = Path(json.loads(camera.read_text())['path'])
            self.assertNotEqual(imported, source)
            self.assertTrue(imported.is_file())
            bundle = runtime.export_job(actor, job['jobId'], self.root / 'export')
            running = runtime.submit(actor, session, IDOL, dict(params, seed=7))
            for _ in range(200):
                if runtime.get_job(actor, running['jobId']).get('artifactProcesses'):
                    break
                time.sleep(.025)
            runtime.cancel(actor, running['jobId'])
            cancelled = runtime.wait(actor, running['jobId'])
            self.assertEqual(cancelled['state'], 'Cancelled')
            self.assertNotIn(running['jobId'], runtime._running)
            runtime.finish_task(actor, session)
            self.assertFalse(camera.exists())
            self.assertFalse(imported.exists())
            self.assertTrue(source.is_file())
            self.assertTrue(Path(bundle['outputs']['file']).is_file())


if __name__ == '__main__':
    unittest.main()
