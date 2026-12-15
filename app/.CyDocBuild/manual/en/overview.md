---
id: overview
title: CyTools_MeshStudio
description: Reconstruct meshes from images, prepare views, remesh, unwrap UVs, texture, rig and inspect 3D assets. Run one operation or chain compatible operations in a workflow.
section: Guide
order: 0
previous:
next: installation#start
revision: e0c9ec5ed728ee8a
---

Reconstruct meshes from images, prepare views, remesh, unwrap UVs, texture, rig and inspect 3D assets. Run one operation or chain compatible operations in a workflow.

## Getting started {#getting-started}

Work through this sequence with a short or disposable example before running a large job.

```steps
{"items": [{"title": "Choose an operation", "body": "Choose the workspace and backend for your source images, video or mesh. Install its engine and weights if required.", "result": "The operation lists its required files, engine and model.", "troubleshooting": "Start with the viewer for an existing mesh. Install an engine only for an operation that needs it."}, {"title": "Run the operation", "body": "Provide the inputs, select the model and device, and adjust the parameters. Use a workflow when several stages must be chained.", "result": "The job reports progress and exposes a result when done."}, {"title": "Inspect and export", "body": "Inspect the generated mesh in the 3D viewer. Orbit, pan and zoom before exporting; inspect textures and topology after remeshing or baking.", "result": "The 3D preview shows the result before you keep a separate copy."}]}
```

```diagram
{"type": "flow", "title": "First workflow", "description": "See what comes before the first result.", "nodes": [{"id": "step-1", "label": "Choose an operation", "x": 0, "y": 0}, {"id": "step-2", "label": "Run the operation", "x": 285, "y": 0}, {"id": "step-3", "label": "Inspect and export", "x": 570, "y": 0}], "edges": [{"from": "step-1", "to": "step-2"}, {"from": "step-2", "to": "step-3"}]}
```

[Read the user guide](doc:guide-lisez-moi).

## Experimental 3D tools {#research-3d}

Open **Tools**, select the operation and choose **Show installation requirements**. The private engines and weights are separate downloads. Some models require access from their provider. Windows inference with the original weights still needs testing. These operations are unverified on Linux.

- Use Pixal3D for one image or 2–64 ordered views with matching Blender camera transforms.
- Select Microsoft TRELLIS.2 to generate a textured GLB from one image. LocalMesh remains available.
- Use Idol for a 3D Gaussian PLY. Open it in the viewer to inspect the splats. The file has no triangles.
- Use Material Anything for a GLB or OBJ with one UV atlas and a prompt. Export the GLB and the separate colour, roughness, metallic and bump maps.

## Choose a topic {#topics}

- [Installation and models](doc:installation)
- [Settings and saved configurations](doc:settings)
- [Troubleshooting](doc:troubleshooting)
- [Automation and API](doc:operations)
