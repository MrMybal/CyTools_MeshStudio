# MeshStudio 0.1.10 • Expérimental / Experimental

[Français](#français) · [English](#english) · [Licences et sources / Notices](ThirdPartyNotices.md)

## Français

Les cinq opérations ci-dessous sont accessibles depuis **Outils**, les workflows et le contrat CLI/MCP. La validation locale couvre les formulaires, la préparation des entrées, les appels simulés des modèles et les formats de sortie. L’installation CUDA complète et la génération avec les poids d’origine restent à valider. Windows x64 est expérimental, Linux n’a pas été vérifié et macOS est exclu.

1. Sélectionnez une opération et réglez ses options, notamment le processeur pour Idol ou le champ de vision pour Pixal3D. Cliquez sur **Voir les prérequis d’installation** pour filtrer les moteurs et modèles. Revenez à la liste complète pour changer de projet.
2. Installez le moteur privé indiqué et les modèles requis. Pour les fichiers à accès contrôlé, suivez le lien officiel, vérifiez les conditions et importez le fichier demandé. Les poids restent dans le stockage des modèles. Les fichiers partagés compatibles peuvent être réutilisés via CyModelHub. En cas d’indisponibilité du service, le diagnostic est limité aux fichiers locaux.
3. Choisissez vos entrées locales et lancez la génération. Utilisez des PNG détourés avec de la transparence pour éviter le modèle RMBG-2.0. Pour les sessions IA temporaires, exportez les résultats à conserver avant `FinishTask`.

Les tailles ci-dessous sont approximatives, en Go décimaux, hors moteurs, caches et fichiers temporaires. Prévoyez de l’espace supplémentaire pour l’installation. Les conditions de certains poids, dont MoGe-2 et FLUX.2-dev, limitent leurs usages.

| Opération | Entrées | Sorties |
| --- | --- | --- |
| `image_to_mesh_pixal3d` | `image`, champ horizontal `manual_fov` en radians ou 0 pour MoGe-2 | GLB texturé |
| `views_to_mesh_pixal3d` | `images` dans l’ordre des caméras, `transforms` au format Blender | GLB texturé |
| `image_to_mesh_trellis2` | `image`, mode de cascade, résolution de texture, cible de triangles | GLB texturé et `grid_resolution` |
| `image_to_gaussians_idol` | `image`, CPU ou CUDA, nombre de gaussiennes multiple de 32 | PLY de gaussiennes 3D, caméra JSON et image préparée |
| `texture_mesh_materialanything` | `mesh_file` GLB ou OBJ, un atlas UV dans [0,1], `prompt` et éventuellement `texture` | GLB et quatre cartes PNG |

**Pixal3D** utilise le moteur `voxel3d`. Comptez environ 25,3 Go pour un mode avec ses décodeurs, NAF et DINOv3 ViT-L/16, puis 22 Go pour ajouter l’autre mode. MoGe-2 ajoute 1,3 Go si la focale est inconnue. Le mode multivue utilise 2 à 64 images. Chaque élément de `frames` doit avoir une matrice caméra vers monde `transform_matrix` de 4 × 4 et un `camera_angle_x` en radians, éventuellement commun à la racine. Seules les images fournies explicitement sont ouvertes. Les chemins inscrits dans le JSON sont ignorés. `num_views=0` utilise toutes les vues.

**TRELLIS.2** utilise la version Microsoft dans `voxel3d` (environ 16,2 Go, dont le même DINOv3 soumis à autorisation). Les opérations LocalMesh existantes restent disponibles. Les deux moteurs de reconstruction peuvent utiliser RMBG-2.0 (1 Go, accès contrôlé) pour les images opaques.

**Idol** utilise le moteur `idol` (environ 6,8 Go avec DINOv3 ViT-H/16+ et le VAE FLUX.2-dev, tous deux soumis à autorisation). Le visualiseur rend directement les gaussiennes. Le PLY ne contient aucun triangle. Sélectionnez CPU et désactivez l’optimisation de compilation pour une installation CPU.

**Material Anything** utilise `materialanything` (environ 16,6 Go). Utilisez un OBJ autonome avec une texture explicitement fournie ou un GLB à texture intégrée. Sans texture, la préparation utilise une base blanche. Le préréglage 2080 traite dix vues principales, avec des images de 1 024 pixels et zéro étape de mise à jour supplémentaire. Le GLB encode la rugosité dans le canal vert et le métal dans le bleu. La carte de relief reste séparée.

## English

Open **Tools**, configure the operation and choose **Show installation requirements** to focus the Installation tab. Install the private engine and its required models. Follow official links and import the requested files for gated weights. Review model terms separately from source licences. Use transparent cut-outs for Pixal3D or TRELLIS.2 to skip RMBG-2.0. Windows x64 is experimental. Linux is unverified and macOS is unsupported. Real inference and CUDA builds remain unverified.

- [Pixal3D](https://github.com/TencentARC/Pixal3D) accepts either a single image with a horizontal field of view in radians (zero selects MoGe-2) or 2–64 ordered images and Blender camera transforms. Each frame needs a 4×4 camera-to-world matrix and a horizontal angle in radians, which may be set globally. JSON paths are ignored. One mode needs about 25.3 GB of weights including shared decoders and gated DINOv3 ViT-L/16. Budget another 22 GB for the second mode.
- [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) adds the original Microsoft pipeline alongside LocalMesh. It shares the `voxel3d` engine and DINOv3 with Pixal3D. The single-image path needs about 16.2 GB. Both pipelines export a textured GLB.
- [Idol](https://github.com/speridlabs/idol-sdk) needs about 6.8 GB including gated DINOv3 ViT-H/16+ and FLUX.2-dev VAE. Use `device=cpu` with `optimize=false` for the CPU engine. The viewer accepts the SDK's binary Gaussian PLY. It has no triangles. The worker also returns `camera_file` and `prepared_file`.
- [Material Anything](https://github.com/3DTopia/MaterialAnything) needs about 16.6 GB. Provide a prompt and a GLB or self-contained OBJ with one UV atlas in [0,1]. An explicit texture takes precedence over an embedded base colour. The fallback is white. This integration uses the 2080 preset, ten principal views, 1024 px and zero extra update steps. The GLB packs roughness in green and metallic in blue. PNG outputs are `base_color_file`, `roughness_file`, `metallic_file` and `bump_file`. Bump remains separate.

### Installation and CLI

Allow extra disk space for Python, build tools, caches and working files. The Windows CUDA builds require a compatible C++ toolchain and the matching CUDA Toolkit for native extensions. The voxel environment targets Python 3.12 and PyTorch 2.8 cu128. Material Anything uses Python 3.10 and PyTorch 2.5.1 cu124. Idol uses Python 3.12 with CPU or cu128 PyTorch. Engine sources and revisions are in [engines.json](../engines.json). Model file plans are in [install.json](../models/install.json). These are optional downloads. No weights or provider credentials are bundled.

From the project root on Windows, inspect the contract and installation before running a job.

```powershell
runtime\python\Scripts\python.exe app\tool.py describe
runtime\python\Scripts\python.exe app\tool.py invoke diagnose --params '{}'
runtime\python\Scripts\python.exe app\tool.py invoke image_to_gaussians_idol --params-file D:\inputs\idol.json
```

Example `idol.json` for a CPU installation

```json
{"image":"D:/inputs/object.png","device":"cpu","num_gaussians":32768,"optimize":false,"seed":42}
```

The same operation IDs, options and output fields apply to workflows and AI clients. Local paths are imported into the job automatically. The main result is `file`. Export results from temporary sessions before `FinishTask`. Model files stay in persistent storage. The integration covers inference and result preview. It excludes upstream training, dataset preparation, video rendering and optional demo servers.

Run `runtime\python\Scripts\python.exe app\tests\test_research.py` for the local adapter tests. They exercise job isolation, cancellation, local model binding and formats using fixtures or substitutes for the neural networks. Real generation requires the corresponding engine, hardware and authorised checkpoints.
