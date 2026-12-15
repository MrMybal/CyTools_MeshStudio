"""CyModelHub integration for this Tool’s model catalogue."""
import time

from cytools_core.model_assets import ModelAssets, discovered


class MeshAssets(ModelAssets):
    """The native client starts its retry delay before the native call. On Windows the
    connection timeout can consume that whole delay. Share one failed probe
    across the catalogue, then retry after the outage, without caching misses.
    """
    retry_at = 0.

    @property
    def unavailable(self):
        return time.monotonic() < self.retry_at

    def verdict(self, requirement):
        if self.unavailable:
            return {'status': 'unavailable'}
        result = super().verdict(requirement)
        if result.get('status') == 'unavailable':
            self.retry_at = time.monotonic() + 3.
        return result


assets = MeshAssets()


def detect_local_models():
    from meshstudio.operations import maintenance
    plans = maintenance.install_plans()
    return [record for item in maintenance.catalogue()['models']
            if (record := discovered(maintenance.ROOT/item['directory'],
                                     maintenance.model_package(item, plans.get(item['id']))))]
