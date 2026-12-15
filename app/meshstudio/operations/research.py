"""One isolated process per upstream run. No AI libraries in the host."""
from pathlib import Path
import secrets

from cytools_core import CyToolError
from cytools_core.model_assets import present

from ..backends import registry as backends
from ..engines import registry as engines
from ..engines.workerhost import WorkerHost
from . import maintenance
from .ai import _resolve_inputs
from .common import GiB, IMAGE_SUFFIXES

INPUT_FIELDS = {
    'image_to_mesh_pixal3d': ['image'],
    'views_to_mesh_pixal3d': ['images', 'transforms'],
    'image_to_mesh_trellis2': ['image'],
    'image_to_gaussians_idol': ['image'],
    'texture_mesh_materialanything': ['mesh_file', 'texture'],
}
SUFFIXES = {'image': IMAGE_SUFFIXES, 'texture': IMAGE_SUFFIXES,
            'mesh_file': ('.obj', '.glb'), 'transforms': ('.json',)}


def inputs(operation, parameters):
    fields = INPUT_FIELDS[operation]
    result = _resolve_inputs(parameters, {f: SUFFIXES[f] for f in fields if f != 'images'},
                             ('images',) if 'images' in fields else ())
    if 'images' in fields and not 2 <= (result['num_views'] or len(result['images'])) <= len(result['images']):
        raise CyToolError('InvalidParameters', 'Select between two and the supplied number of views.')
    if 'num_gaussians' in result and result['num_gaussians'] % 32:
        raise CyToolError('InvalidParameters', 'Gaussian count must be a multiple of 32.')
    if result.get('device') == 'cpu' and result['optimize']:
        raise CyToolError('InvalidParameters', 'torch.compile optimisation requires CUDA.')
    if 'prompt' in result and not result['prompt'].strip():
        raise CyToolError('InvalidParameters', 'A material prompt is required.')
    if result['seed'] < 0:
        result['seed'] = secrets.randbelow(2 ** 31)
    return result


def required_models(backend, parameters):
    names = set(backend.models)
    if backend.id == 'pixal3d':
        if 'images' in parameters:
            names -= {'pixal3d', 'moge-2-vitl'}
        else:
            names.discard('pixal3d-mv')
            if parameters.get('manual_fov'):
                names.discard('moge-2-vitl')
    # The worker loads the ONNX session only for opaque inputs.
    names.discard('rmbg2-onnx')
    return names


def resolve_models(backend, parameters):
    required = required_models(backend, parameters)
    plans = maintenance.install_plans()
    entries = {item['id']: item for item in maintenance.catalogue()['models']}
    paths, missing = {}, []
    for key in sorted(required | ({'rmbg2-onnx'} & set(backend.models))):
        item, plan = entries[key], plans[key]
        root = maintenance.model_directory(item, plan)
        if present(root, maintenance.model_package(item, plan)['files']):
            paths[key] = str(root.resolve())
        elif key in required:
            missing.append({'model': key, 'page': plan['page'], 'accessRequired': item['source']['gated']})
    if missing:
        from shared_models import assets
        if assets.unavailable:
            raise CyToolError('ServiceUnavailable',
                              'CyModelHub is unavailable. Retry or install locally via Installation > Models: '
                              + ', '.join(m['model'] for m in missing),
                              recoverable=True, details={'missingLocally': missing})
        gated = [m['page'] for m in missing if m['accessRequired']]
        raise CyToolError('AccessRequired' if gated else 'MissingModel',
                          'Open Installation > Models for ' + ', '.join(m['model'] for m in missing)
                          + ('. Request access at ' + ', '.join(gated) if gated else ''),
                          recoverable=True, details={'missing': missing})
    return paths


def estimate(resource, parameters):
    budget = dict(resource)
    if parameters.get('device') == 'cpu':
        budget.update(vramBytes={}, ramBytes=24 * GiB)
    elif 'num_gaussians' in parameters:
        budget['vramBytes'] = {'auto': (10 if parameters['num_gaussians'] <= 262144 else 20) * GiB}
    elif not parameters.get('low_vram', True) or parameters.get('resolution') == 1536:
        budget['vramBytes'] = {'auto': 24 * GiB}
    return budget


def reservation(resource, parameters, capacity):
    """Match the scheduler's NVIDIA device to the one visible inside this job."""
    budget = estimate(resource, parameters)
    wanted = budget.get('vramBytes', {}).get('auto')
    if wanted:
        gpu = str(parameters['gpu'])
        available = capacity.get('vramBytes', {}).get(gpu, 0)
        if not available:
            raise CyToolError('MissingGPU', f'CUDA device {gpu} is unavailable.', recoverable=True)
        budget['vramBytes'] = {gpu: min(wanted, available)}
    return budget


def register(runtime, services):
    def make(spec):
        operation = spec['id']
        backend = backends.get(spec['supportedBackends'][0])
        defaults = {k: v['default'] for k, v in spec['inputSchema']['properties'].items() if 'default' in v}

        def handler(context, parameters):
            params = inputs(operation, {**defaults, **parameters})
            context.cancellation.check()
            info = engines.require(backend.engine)
            if params.get('device', 'cuda') == 'cuda' and (info.get('report') or {}).get('cpuOnly'):
                raise CyToolError('MissingGPU', 'Select CPU or repair the engine with CUDA.', recoverable=True)
            models = resolve_models(backend, params)
            env = engines.worker_environment(backend.engine)
            cpu = params.get('device') == 'cpu'
            env.update(CUDA_DEVICE_ORDER='PCI_BUS_ID', CUDA_VISIBLE_DEVICES='' if cpu else str(params['gpu']),
                       GRADIO_ANALYTICS_ENABLED='False',
                       PYTHONDONTWRITEBYTECODE='1', HF_HUB_DISABLE_IMPLICIT_TOKEN='1')
            if not cpu:
                services.pool.make_exclusive(backend.id)
            # Changing CUDA_VISIBLE_DEVICES after torch has initialised would select the wrong card.
            # Upstream globals, cwd and caches are also confined to this job.
            out = Path(context.path('outputs/result')).parent.resolve()
            work = Path(context.path('intermediate/run')).parent.resolve()
            host = WorkerHost(backend.id, [info['python'], backend.worker_script()], cwd=work, env=env,
                              log_path=context.path('logs/inference.log'), idle_seconds=0)
            try:
                return host.run_job(context, operation, {'parameters': params, 'models': models,
                                                        'output': str(out)}, timeout=10800)
            finally:
                host.stop()

        def reserve(parameters, backend, model):
            return reservation(spec['resourceRequirements'], {**defaults, **parameters}, runtime.ledger.capacity)
        runtime.register(operation, handler, estimate=reserve)
        return handler

    return {op['id']: make(op) for op in runtime.descriptor['operations'] if op['id'] in INPUT_FIELDS}
