<table width="100%">
  <tr>
    <td width="300" align="left" valign="top">
      <a href="https://mrmybal.github.io/CyTools_MeshStudio/">Website</a><br>
      <a href="https://mrmybal.github.io/CyTools_MeshStudio/Documentation.html#/en/overview">Documentation</a><br>
      <a href="https://github.com/MrMybal/CyTools_MeshStudio">GitHub</a><br><br>
      <sub>README</sub><br>
      <a href="README.md">English</a> · <a href="README.fr.md">Français</a>
    </td>
    <td width="400" align="center" valign="middle">
      <a href="https://mrmybal.github.io/CyTools_MeshStudio/"><img src="app/assets/branding/logo.png" alt="CyTools MeshStudio logo" width="128"></a>
    </td>
    <td width="300" align="right" valign="top">
      <p><sub>Application license</sub><br><a href="LICENSE"><strong>GPL-3.0-only</strong></a></p>
      <p><sub>Application version</sub><br><a href="https://github.com/MrMybal/CyTools_MeshStudio/releases/latest"><strong>0.1.10</strong></a><br><strong>EXPERIMENTAL</strong></p>
      <p><a href="https://github.com/MrMybal/CyTools_MeshStudio/releases/latest"><strong>Download</strong></a><br><sub>Windows x64 · Linux x64</sub></p>
    </td>
  </tr>
</table>

<h1 align="center">CyTools MeshStudio</h1>

[Pixal3D, TRELLIS.2, Idol and Material Anything](app/Docs/Research3D.md#english) add five experimental operations. Install weights separately. Inference with the original weights remains unverified.

## CyInstaller releases

Windows setup and Linux packages are published in [GitHub Releases](https://github.com/MrMybal/CyTools_MeshStudio/releases/latest). Use the complete portable ZIP for a movable copy. Updates opens the CyInstaller engine belonging to this copy. GitHub mode verifies release assets over HTTPS using SHA-256. Keep a backup of data when adopting a fresh managed copy.

The Windows setup and Linux `.run` suggest a folder named `CyTools_MeshStudio`. For a per-user install, the default is `%LOCALAPPDATA%\Programs\CyTools_MeshStudio` on Windows and `~/.local/opt/CyTools_MeshStudio` on Linux. The installer lets you choose another available directory you can write to. The `.deb` uses paths managed by APT and stores working data in the user's XDG data directory.

If a previous installation occupies the target or you want to move a managed installation, close the app and back up your settings and data outside the program folder. Use that installation's uninstaller, keep your data, then run setup in an available directory and restore the backup. Keep the `_cyinstall/` directory with a portable copy when moving it.

Maintained by **Cyberalien**.


Reconstruct, inspect and process meshes in one desktop workspace. Choose a compatible engine, prepare the views and continue with topology, UVs or materials. For 3D artists and technical creators who need visual inspection and composable mesh operations.

> **EXPERIMENTAL · 0.1.10**
>
> Windows and Linux x64 builds are available for evaluation. Backend coverage varies by platform. Read the [version notes and known limitations](VERSION.md).

[![Interactive viewer · procedural demonstration mesh, not an AI reconstruction.](website/assets/showcase/viewer.webp)](website/assets/showcase/viewer.webp)

*Interactive viewer · procedural demonstration mesh, not an AI reconstruction.*


## The application

### Reconstruction

Image reconstruction paths include TripoSR, SPAR3D and LocalMesh / TRELLIS.2. Each engine has its own installation, parameters and model access. Prepare or validate views before running a larger workflow.

[![Reconstruction workspace · operation parameters and engine selection.](website/assets/showcase/reconstruction.webp)](website/assets/showcase/reconstruction.webp)

*Reconstruction workspace · operation parameters and engine selection.*


### Inspect the result

Inspect results in an embedded 3D viewport. Orbit or move the camera freely, zoom into the surface and change scene and lighting presets before judging the output.

### Topology & materials

Run remeshing, UV and PBR operations with their actual settings. Baking exposes resolution, channels and export controls. Compatible rigging and motion tools are separate backends with separate prerequisites.

[![PBR form · texture size, UV handling and material channels.](website/assets/showcase/pbr.webp)](website/assets/showcase/pbr.webp)

*PBR form · texture size, UV handling and material channels.*


## Features

- **Reconstruction:** TripoSR, SPAR3D, LocalMesh/TRELLIS.2 and additional declared backends, each with its own model and validation limits.
- **Geometry:** AutoRemesher/QuadWild paths, mesh inspection/editing/conversion and UV unwrap/repack operations.
- **Materials and views:** PBR baking, texture controls, view preparation and multi-view validation.
- **Result inspection:** embedded 3D viewer with orbit/free camera, close inspection, scene presets and studio lighting.
- **Composable workflows:** saved operation chains and CLI/MCP access. Optional rigging, motion and refinement backends require their own prerequisites; not every path is validated end to end.

**Desktop and automation:** English is the default interface language; French is selectable in Options. Save/load generation configurations, follow copyable application logs and use the declared operations through the CLI or MCP. The [manual](https://mrmybal.github.io/CyTools_MeshStudio/Documentation.html#/en/overview) describes the real parameters and output contracts.

---

## Installation

Releases include builds for **Windows x64** and **Linux x64**. Each portable ZIP includes its private Python runtime and base UI/media dependencies. Models and optional heavy engines are separate downloads.

1. [Download CyTools MeshStudio 0.1.10](https://github.com/MrMybal/CyTools_MeshStudio/releases/download/v0.1.10/CyTools_MeshStudio-0.1.10-win-x64-portable.zip).
2. Extract the complete ZIP into a writable folder. Keep `app/` and `runtime/` beside the launcher.
3. Open **CyTools_MeshStudio.exe**. Use the installation/model workspace for the components you need; review each component licence and any provider access conditions before download.

No machine Python is needed just to open the portable application. Source setup and some optional engine installers require additional tools such as Git. Keep the full release folder; the standalone `.exe` or an `app` update ZIP alone is not a complete installation.

Experimental, tested on Windows with NVIDIA hardware. Linux installation and basic launch were checked on Ubuntu 24.04 under WSL 2. Not every installed backend has been run end to end: Hi3DGen GPU inference, some LocalMesh+ paths and high-resolution refinement remain unvalidated. WHAM needs separately licensed SMPL files. Model licences and access vary.

### Updates and data

For an existing compatible installation, use its Updates page and the matching application update package. Keep `data/`, installed engines and models. An update for another runtime ABI must not be forced. If the required runtime changes, use the complete portable release in a separate folder and follow the migration instructions.

## Source, build and required libraries

<details>
<summary>Windows source setup and optional build tools</summary>


Use Python **3.12** for the base source environment. Git is needed for cloning and pinned Git requirements. Building the launcher needs the MSVC x64 Build Tools; use a developer command prompt.

```powershell
git clone https://github.com/MrMybal/CyTools_MeshStudio.git
cd CyTools_MeshStudio
py -3.12 -m venv runtime\python
runtime\python\Scripts\python.exe -m pip install --find-links app/packages -r app\requirements.txt
powershell -File app\build_launcher.ps1
.\CyTools_MeshStudio.exe
```

The exact base requirements are in [app/requirements.txt](app/requirements.txt). Engines use their own environments and model catalogues; installing the base environment does not install them. Follow the [developer setup](app/README.md) for the detailed build and optional components.

A source build also needs the geometry engine and its AutoRemesher/QuadWild native executables; these are already included in the portable archive. The Installation page sets up other backends separately. Engine environments are tied to their installation path.

</details>

---

## License

**CyTools MeshStudio is licensed under [GPL-3.0-only](LICENSE).** CyToolsCore, CyUI and CyDoc remain MIT components; their licences do not change the application licence. Optional engines, plugins and model weights retain their own terms.

### Main components and third-party libraries

| Library · source | License · terms | Use / scope |
| --- | --- | --- |
| [CyToolsCore 0.15.1](https://github.com/MrMybal/CyToolsCore) | [MIT](LICENCES/CyToolsCore-MIT.txt) | SDK/runtime: jobs, sessions, resources, CLI and MCP. |
| [CyMCPSDK 0.8.0](https://github.com/MrMybal/CyMCPSDK) | [MIT](LICENCES/CyMCPSDK-MIT.txt) | Native CLI, JSONL, HTTP and MCP. |
| [CyUI 1.2.0](https://github.com/MrMybal/CyUI) | [MIT](LICENCES/CyUI-MIT.txt) | Selected bundled Python UI modules. |
| [CyDoc 0.1.0](https://github.com/MrMybal/CyDoc) | [MIT](LICENCES/CyDoc-MIT.txt) | Bundled offline reader; Node/npm are authoring/build tools only. |
| [Dear ImGui / imgui-bundle](https://github.com/pthom/imgui_bundle) | [MIT + component notices](https://github.com/pthom/imgui_bundle/blob/main/LICENSE) | Desktop renderer and its bundled native components. |
| [CPython 3.12](https://www.python.org/) | [PSF + component notices](LICENCES/Python-3.12-PSF.txt) | Private runtime included in the Windows portable archive. |
| [ModernGL / trimesh](app/requirements.txt) | [MIT](LICENCES/SOURCES.txt) | Base mesh handling and OpenGL preview. |
| [AutoRemesher 1.2.0](https://github.com/huxingyi/autoremesher) | [MIT](LICENCES/AutoRemesher-MIT.txt) | Native geometry program in the Windows portable build. |
| [QuadWild Bi-MDF](https://github.com/cgg-bern/quadwild-bimdf) | [GPL-3.0](LICENCES/QuadWild-BiMDF-GPL-3.0.txt) | Native quad-remeshing program; bundled Qt retains LGPL terms. |
| [Qt](https://www.qt.io/) | [LGPL-3.0](LICENCES/Qt-LGPL-3.0.txt) | Component of the native geometry distribution. |
| [uv](https://github.com/astral-sh/uv) | [MIT OR Apache-2.0](LICENCES/uv-MIT.txt) | Bundled environment/setup utility; the alternative Apache notice is also retained. |
| [Reconstruction / rigging / motion engines](app/engines.json) | [Engine and model-specific terms](app/licenses.json) | Downloaded separately; Stability, non-commercial and SMPL restrictions may apply. |

This table indexes the main components; it does not replace their complete transitive notices. Retain [LICENCES/](LICENCES/), [app/licenses.json](app/licenses.json), the licences beside installed packages and the notices in each optional engine/model. CUDA libraries, when installed, also retain NVIDIA’s terms.

## References and links

- [Documentation](https://mrmybal.github.io/CyTools_MeshStudio/Documentation.html#/en/overview)
- [Website](https://mrmybal.github.io/CyTools_MeshStudio/)
- [Source repository](https://github.com/MrMybal/CyTools_MeshStudio) · [Releases and checksums](https://github.com/MrMybal/CyTools_MeshStudio/releases)
- [Issue tracker](https://github.com/MrMybal/CyTools_MeshStudio/issues) · [Version notes](VERSION.md)
- [Developer setup](app/README.md)

<details>
<summary><strong>AI Usage</strong></summary>

- [Start here: project agent guide](app/AGENTS.md) — product rules and important files.
- [Operations and AI integration](app/Documentation/DocAI.md) — actual tool contracts and task usage.
- [Build this application](app/README.md) — source setup and application-specific commands.

</details>


## Native AI communication

CyToolsCore **0.15.1** uses **CyMCPSDK 0.8.0** for native CLI, JSONL, HTTP and MCP. Discover all effective options with `ai_communication_status` (`includeOperations: true`). Export wanted task results before cleanup. This first migration requires the full Windows package; application-only updates are for installations that already have the native runtime.

Source-build dependency: `app/packages/cytools_core-0.15.1-py3-none-win_amd64.whl`. See [developer instructions](app/README.md) for native builds.


## Local MCP access

Core **0.12.0** embeds native CyMCPSDK commit **`34d4bca`**. From the Tool root, start
the local service explicitly:

```powershell
runtime/python/Scripts/python.exe app/tool.py --data-dir data/jobs serve --port 8766
```

Free is the initial profile: connect using only `http://127.0.0.1:8766/mcp`. All exposed
operations are callable without a token or additional transport approval. Arguments,
licence acceptance and explicit destructive-action confirmations remain business rules.
The portable API is at `/v1`; the listener binds only to 127.0.0.1.

Missing choices migrate to Free; explicit profiles are preserved. Use the server option
`--access-profile free`, `--access-profile local_controlled`, `--access-profile token_only`
or `--access-profile protected_access`. Local controlled applies host-selected permissions.
Token only and Protected require a valid token; Protected retains credential permissions.
With the command above, the choice persists in `data/jobs/communication.json`. Restart
the service to change the active profile. CLI/embedded and chat-provider permissions
are unchanged. Use `ai_communication_status` with `includeOperations: true` for discovery.

Install the full Windows package for this native runtime update; app-only updates reject
the old runtime ABI. For a local source upgrade, install the bundled wheel:

```powershell
runtime/python/Scripts/python.exe -m pip install --no-deps app/packages/cytools_core-0.15.1-py3-none-win_amd64.whl
```

Export wanted task files before `cy_finish_task`. Task cleanup preserves original inputs,
installed models, conversations and persistent project documents.

## Shared models with CyModelHub

CyToolsCore 0.15.1 registers the application's detected local models with CyModelHub
in the background at startup. The application can read verified compatible weights at
their shared paths. Use Options to inspect or refresh the catalogue, or use
`model_hub_sync_status` and `model_hub_sync` through CLI/MCP. Install CyModelHub separately.

Direct shared-path loading is available for TripoSR, SPAR3D, WHAM and UniRig. Other engines use their existing local paths.

[CyEIP local and remote engines](app/Docs/EnginePeer.md).

[First steps in the offline manual](app/Documentation/Documentation.html#/en/overview/getting-started). In the application, press **F1** for local help.

## MCP discovery

Code Mode and the on-demand documentation index are enabled with CyToolsCore 0.15.1. Use `cy_tools_search` with `view: "documentation"`, `cy_resources_read` for the agent guide, and `cy_tools_execute` to chain operations. Use `--mcp-catalog direct` for clients using the previous tool names.
