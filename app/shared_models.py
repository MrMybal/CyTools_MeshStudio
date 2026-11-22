"""CyModelHub integration for this Tool’s model catalogue."""
from cytools_core.model_assets import ModelAssets, discovered, package

assets = ModelAssets()


def detect_local_models():
    from meshstudio.operations import maintenance
    plans = maintenance.install_plans()
    return [record for item in maintenance.catalogue()['models']
            if (record := discovered(maintenance.ROOT/item['directory'],
                                     maintenance.model_package(item, plans.get(item['id']))))]
