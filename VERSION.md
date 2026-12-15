# CyTools MeshStudio — version notes

## 0.1.10

[Pixal3D, TRELLIS.2, Idol and Material Anything](app/Docs/Research3D.md#english) add five experimental operations. Install weights separately. Inference with the original weights remains unverified.

The viewer opens Idol 3D Gaussian splats. The Installation panel filters requirements for the selected operation. Windows and Linux installers and portable ZIPs are in [release 0.1.10](https://github.com/MrMybal/CyTools_MeshStudio/releases/tag/v0.1.10).

## 0.1.9

MCP Code Mode and on-demand documentation. [GitHub Releases](https://github.com/MrMybal/CyTools_MeshStudio/releases/latest).

## 0.1.7

Register detected local models with CyModelHub on startup and reuse verified shared paths.


[Français](VERSION.fr.md) · [README](README.md)

## 0.1.6 archive

**0.1.6 · EXPERIMENTAL · Windows x64**

This is the application version, not the version of its SDK or UI library. This experimental release is intended for evaluation.

- [Published release and checksums](https://github.com/MrMybal/CyTools_MeshStudio/releases/tag/v0.1.6)
- [Portable Windows download](https://github.com/MrMybal/CyTools_MeshStudio/releases/download/v0.1.6/CyTools_MeshStudio-0.1.6-windows-x64.zip)

## Changes in this binary release

- Complete English/French CyDoc manual with navigation, search, contextual help and the relevant media.
- Offline reader and the existing native operation contracts retained.
- Python runtime ABI and model/engine requirements unchanged from the preceding application release.

The product showcase, README layout and repository navigation were added after this binary release. They do not announce a new executable or imply that later source changes shipped in the ZIP.

## Component versions

| Component | Version | Role |
| --- | --- | --- |
| CyTools MeshStudio | 0.1.6 | Application |
| CyToolsCore | 0.10.1 | SDK / runtime |
| CyUI | 1.2.0 | Selected UI modules |
| CyDoc | 0.1.0 | Bundled reader |

## Documented limitations

Experimental, tested on Windows with NVIDIA hardware. Linux is unvalidated. Not every installed backend has been run end to end: Hi3DGen GPU inference, some LocalMesh+ paths and high-resolution refinement remain unvalidated. WHAM needs separately licensed SMPL files. Model licences and access vary.

Engines and weights are installed separately. A declared operation or a downloadable model is not evidence that every parameter combination, hardware configuration or model has been validated. Retain the licences delivered with your installed release.

## Bug reports and updates

The current release notes do not publish a bug-by-bug ticket list. Use the issue tracker for confirmed reports; the limitations above describe platform and optional-component availability.

- [Issue tracker](https://github.com/MrMybal/CyTools_MeshStudio/issues)
- [All releases](https://github.com/MrMybal/CyTools_MeshStudio/releases)

For a compatible existing installation, use its update stream and preserve data/models. A runtime ABI change requires its matching complete distribution; do not force an incompatible app-only update.


Native CLI / JSONL / HTTP / MCP through CyMCPSDK 0.7.1, packaged Core 0.11.0, complete AI capability discovery, task export and cleanup instructions.


Core 0.12.0: native CyMCPSDK 34d4bca, Free by default; explicit profiles preserved.
