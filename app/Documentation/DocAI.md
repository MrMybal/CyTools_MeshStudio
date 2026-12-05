# Documentation integration notes for coding assistants

This file is for assistants working on the application's documentation. The human manual opens through Documentation.html. Do not import this file into its content, navigation or search index.

```json
{
  "application": "CyTools_MeshStudio",
  "version": "0.1.7",
  "entry": "Documentation.html",
  "manifest": "DocData/manifest.json",
  "defaultLocale": "en",
  "publishedLocales": [
    "en",
    "fr"
  ],
  "modules": [
    "gallery",
    "image",
    "mesh"
  ]
}
```

## Human reader first

Write the manual for people using the application: clear tasks, useful examples, readable media captions and accessible controls. Preserve the application's own terminology and logo. Show complete labels in tooltips when space requires truncation.

Keep documentation build instructions, AI instructions, migration inventories, audit results and verification history outside the human manual. Store assistant guidance in this DocAI.md sidecar, and keep private working records in the source repository. Mark existing internal Markdown with audience: internal or audience: ai to exclude it from an export.

## Languages

English is the source/default language; a complete French translation is mandatory. Keep the same page IDs and explicit anchors across translations. Translate prose, titles, descriptions, captions, annotations and media explanations; code and API identifiers retain their proper spelling. Do not copy original-language prose into another locale, use placeholders, or declare a partially translated manual complete.

The build fails before publishing when English or French has missing/empty pages or explicitly outdated sourceRevision values. Additional incomplete locales are withheld. This structural check cannot judge translation quality: read the translations before publishing. Do not restore a mixed-language fallback banner or expose incomplete languages in the selector.

## Files and integration

Ship Documentation.html, this DocAI.md, and the complete DocData directory together. The HTML is the reader itself; all runtime scripts, media, styles, notices, manifests and optional version exports are inside DocData. Open the HTML through file:// with no web server, runtime CDN or remote font.

Source Markdown, asset inputs, tooling and the build configuration belong in App/.CyDocBuild/. The CLI looks for .CyDocBuild/cydoc.config.json by default; its output is the sibling App/Documentation/. Edit those inputs and rebuild. Do not edit generated data.js or manifest.json by hand. Authored media and logos use logical assets/ paths; do not prepend DocData in the source content. Custom readers use context.assetUrl for display and retain logical paths for binary providers and annotation identities.

Review documentation against the application's current UI, behavior and public APIs, then correct obsolete descriptions. Organize topics and subpages as a tree. Public function APIs, signatures, includes, imports and modules may be documented; never publish raw source listings or implementation bodies. apiIndex creates API-only references; the legacy sourceIndex option does not restore source browsing. Keep source trees outside the manual's assets.

Select only useful optional modules. A gallery also needs each item's reader; only mesh requires Three.js. Keep image enlargement inside the documentation window and preserve keyboard, touch and Escape controls.

Use Documentation.html#/LOCALE/PAGE/ANCHOR for contextual help, with correctly encoded stable IDs. Preserve existing deep links or add validated aliases. Legacy index.html files may remain solely as compatibility redirects. Test the exported manual and the application's help entry on the target platform; report only checks actually performed.


# CyTools_MeshStudio — application integration

Use the installed private Python interpreter and `app/tool.py`. CLI inspection: `describe`, `list-operations`, and `describe-operation OPERATION_ID`; MCP: `mcp`. File inputs accept readable absolute paths and are automatically imported into the task. Export wanted outputs before finishing a temporary task. Never accept a model licence or file modification confirmation for the user.

## Public operation contracts

```json
[
  {
    "id": "remesh_auto",
    "name": "Quad remesh (AutoRemesher)",
    "description": "Rebuild the topology as a quad dominant mesh with the official AutoRemesher program. Geometry only: UV sets and materials of the input are not carried over, and the quad target is approximate.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "input_file": {
          "type": "string",
          "minLength": 1,
          "maxLength": 4096,
          "x-cy-kind": "File"
        },
        "target_quads": {
          "type": "integer",
          "default": 1000,
          "minimum": 16,
          "maximum": 100000
        },
        "edge_scaling": {
          "type": "number",
          "default": 1,
          "minimum": 1,
          "maximum": 4
        },
        "sharp_edge": {
          "type": "number",
          "default": 90,
          "minimum": 30,
          "maximum": 180
        },
        "smooth_normal": {
          "type": "number",
          "default": 0,
          "minimum": 0,
          "maximum": 180
        },
        "adaptivity": {
          "type": "number",
          "default": 1,
          "minimum": 0,
          "maximum": 1
        },
        "anisotropy": {
          "type": "number",
          "default": 1,
          "minimum": 0,
          "maximum": 1
        }
      },
      "required": [
        "input_file"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "file": {
          "type": "string"
        },
        "report": {
          "type": "string"
        },
        "log": {
          "type": "string"
        },
        "mimeType": {
          "type": "string"
        },
        "vertices": {
          "type": "integer",
          "minimum": 0
        },
        "faces": {
          "type": "integer",
          "minimum": 0
        },
        "quads": {
          "type": "integer",
          "minimum": 0
        },
        "nonQuads": {
          "type": "integer",
          "minimum": 0
        },
        "quadRatio": {
          "type": "number",
          "minimum": 0,
          "maximum": 1
        }
      },
      "required": [
        "file",
        "report",
        "log",
        "mimeType",
        "vertices",
        "faces",
        "quads",
        "nonQuads",
        "quadRatio"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 4294967296,
      "diskBytes": 536870912,
      "cpuThreads": 4
    },
    "supportedBackends": [
      "autoremesher"
    ],
    "permissions": [
      "filesystemExternal"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Topology",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_AutoRemesher",
      "operation": "remesh",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "remesh_field",
    "name": "Quad remesh (QuadWild Bi-MDF)",
    "description": "Field aligned quadrangulation of a triangulated mesh with the official QuadWild Bi-MDF binaries. Slower than AutoRemesher and bounded by a solver time limit, but follows the curvature field.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "input": {
          "type": "string",
          "minLength": 1,
          "x-cy-kind": "File"
        },
        "preRemesh": {
          "type": "boolean",
          "default": true
        },
        "featureAngle": {
          "type": "number",
          "minimum": 0,
          "maximum": 180,
          "default": 35
        },
        "scale": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 10,
          "default": 1
        },
        "align": {
          "type": "boolean",
          "default": true
        },
        "solverSeconds": {
          "type": "integer",
          "minimum": 1,
          "maximum": 3600,
          "default": 200
        }
      },
      "required": [
        "input"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "vertices": {
          "type": "integer",
          "minimum": 0
        },
        "faces": {
          "type": "integer",
          "minimum": 0
        },
        "quads": {
          "type": "integer",
          "minimum": 0
        },
        "triangles": {
          "type": "integer",
          "minimum": 0
        },
        "file": {
          "type": "string"
        },
        "report": {
          "type": "string"
        },
        "mimeType": {
          "type": "string"
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "vertices",
        "faces",
        "quads",
        "triangles",
        "file",
        "report",
        "mimeType",
        "warnings"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 6442450944,
      "diskBytes": 536870912,
      "cpuThreads": 4
    },
    "supportedBackends": [
      "quadwild"
    ],
    "permissions": [
      "filesystemExternal"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Topology",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_QuadWild",
      "operation": "remesh",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "uv_unwrap",
    "name": "UV unwrap (xatlas)",
    "description": "Generate UV charts and pack them into a single atlas with xatlas.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "input": {
          "type": "string",
          "minLength": 1,
          "title": "Mesh OBJ / PLY / STL",
          "x-cy-kind": "File"
        },
        "resolution": {
          "type": "integer",
          "minimum": 64,
          "maximum": 4096,
          "default": 1024
        },
        "padding": {
          "type": "integer",
          "minimum": 0,
          "maximum": 32,
          "default": 4
        },
        "iterations": {
          "type": "integer",
          "minimum": 1,
          "maximum": 10,
          "default": 1
        },
        "maxCost": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 10,
          "default": 2.0
        },
        "bruteForce": {
          "type": "boolean",
          "default": false
        },
        "rotateCharts": {
          "type": "boolean",
          "default": true
        },
        "blockAlign": {
          "type": "boolean",
          "default": false
        },
        "fixWinding": {
          "type": "boolean",
          "default": false
        }
      },
      "required": [
        "input"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "mesh": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "preview": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "mapping": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "report": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "vertices": {
          "type": "integer",
          "minimum": 0
        },
        "triangles": {
          "type": "integer",
          "minimum": 0
        },
        "charts": {
          "type": "integer",
          "minimum": 0
        },
        "width": {
          "type": "integer",
          "minimum": 0
        },
        "height": {
          "type": "integer",
          "minimum": 0
        },
        "utilization": {
          "type": "number",
          "minimum": 0,
          "maximum": 1
        }
      },
      "required": [
        "mesh",
        "preview",
        "mapping",
        "report",
        "vertices",
        "triangles",
        "charts",
        "width",
        "height",
        "utilization"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 2147483648,
      "diskBytes": 268435456
    },
    "supportedBackends": [
      "xatlas"
    ],
    "permissions": [
      "filesystemExternal"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "UV",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_Xatlas",
      "operation": "unwrap",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "uv_repack",
    "name": "UV repack (xatlas)",
    "description": "Repack the UV charts the mesh already carries, without recomputing the parametrisation.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "input": {
          "type": "string",
          "minLength": 1,
          "title": "Mesh OBJ / PLY / STL",
          "x-cy-kind": "File"
        },
        "resolution": {
          "type": "integer",
          "minimum": 64,
          "maximum": 4096,
          "default": 1024
        },
        "padding": {
          "type": "integer",
          "minimum": 0,
          "maximum": 32,
          "default": 4
        },
        "iterations": {
          "type": "integer",
          "minimum": 1,
          "maximum": 10,
          "default": 1
        },
        "maxCost": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 10,
          "default": 2.0
        },
        "bruteForce": {
          "type": "boolean",
          "default": false
        },
        "rotateCharts": {
          "type": "boolean",
          "default": true
        },
        "blockAlign": {
          "type": "boolean",
          "default": false
        },
        "fixWinding": {
          "type": "boolean",
          "default": false
        }
      },
      "required": [
        "input"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "mesh": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "preview": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "mapping": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "report": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "vertices": {
          "type": "integer",
          "minimum": 0
        },
        "triangles": {
          "type": "integer",
          "minimum": 0
        },
        "charts": {
          "type": "integer",
          "minimum": 0
        },
        "width": {
          "type": "integer",
          "minimum": 0
        },
        "height": {
          "type": "integer",
          "minimum": 0
        },
        "utilization": {
          "type": "number",
          "minimum": 0,
          "maximum": 1
        }
      },
      "required": [
        "mesh",
        "preview",
        "mapping",
        "report",
        "vertices",
        "triangles",
        "charts",
        "width",
        "height",
        "utilization"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 2147483648,
      "diskBytes": 268435456
    },
    "supportedBackends": [
      "xatlas"
    ],
    "permissions": [
      "filesystemExternal"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "UV",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_Xatlas",
      "operation": "repack",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "texture_pbr",
    "name": "Bake PBR channels",
    "description": "Bake Base Color, Metallic, Roughness and Alpha into a UV atlas, plus the glTF packed metallic-roughness map. Colour carried by the mesh is baked; channels the mesh does not carry are derived with documented deterministic heuristics, not generated by a model.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "minLength": 1,
          "maxLength": 1024,
          "x-cy-kind": "File",
          "description": "Mesh path inside the configured mesh root: GLB, GLTF, OBJ, PLY, STL, OFF.",
          "x-cy-ui": {
            "help": "Relative to CYTOOLS_TRELLIS2TEXTURE_MESH_ROOT; absolute paths must stay inside it."
          }
        },
        "resolution": {
          "enum": [
            512,
            1024,
            2048,
            4096
          ],
          "default": 1024,
          "x-cy-kind": "Enum",
          "description": "Square size in texels of every generated map."
        },
        "uv_mode": {
          "enum": [
            "auto",
            "keep",
            "unwrap",
            "grid"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "auto keeps existing UV and unwraps only when there is none; keep fails without UV; unwrap rebuilds an atlas with xatlas and falls back to grid if xatlas fails; grid gives every triangle its own cell, which never overlaps but wastes texels."
        },
        "padding_pixels": {
          "type": "integer",
          "minimum": 0,
          "maximum": 64,
          "default": 8,
          "x-cy-kind": "Integer",
          "description": "Texels of nearest-neighbour padding grown around each UV island."
        },
        "cavity_delight": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.0,
          "x-cy-kind": "Float",
          "description": "Brightens concave areas to attenuate shading baked into the source colour. Geometric heuristic, not an inverse-rendering de-lighting.",
          "x-cy-ui": {
            "advanced": true,
            "step": 0.05
          }
        },
        "metallic_mode": {
          "enum": [
            "constant",
            "estimate",
            "source"
          ],
          "default": "constant",
          "x-cy-kind": "Enum",
          "description": "constant writes metallic_value; estimate applies the documented colour heuristic; source resamples the metallic-roughness texture of the mesh."
        },
        "metallic_value": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.0,
          "x-cy-kind": "Float",
          "description": "Constant metallic, and lower bound of the estimated metallic.",
          "x-cy-ui": {
            "step": 0.05
          }
        },
        "roughness_mode": {
          "enum": [
            "estimate",
            "constant",
            "source"
          ],
          "default": "estimate",
          "x-cy-kind": "Enum",
          "description": "estimate applies the documented detail heuristic; constant writes roughness_value; source resamples the mesh metallic-roughness texture."
        },
        "roughness_value": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.5,
          "x-cy-kind": "Float",
          "description": "Constant roughness, and centre of the estimated roughness.",
          "x-cy-ui": {
            "step": 0.05
          }
        },
        "alpha_mode": {
          "enum": [
            "from_source",
            "opaque",
            "from_coverage"
          ],
          "default": "from_source",
          "x-cy-kind": "Enum",
          "description": "from_source keeps the source transparency; opaque writes white; from_coverage marks the texels covered by a triangle, without padding."
        },
        "export_glb": {
          "type": "boolean",
          "default": true,
          "x-cy-kind": "Boolean",
          "description": "Also write a GLB carrying the UV layout and the generated PBR material."
        }
      },
      "required": [
        "mesh_file"
      ],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "properties": {
              "metallic_mode": {
                "const": "constant"
              }
            },
            "required": [
              "metallic_mode"
            ]
          },
          "then": {
            "required": [
              "metallic_value"
            ]
          }
        },
        {
          "if": {
            "properties": {
              "roughness_mode": {
                "const": "constant"
              }
            },
            "required": [
              "roughness_mode"
            ]
          },
          "then": {
            "required": [
              "roughness_value"
            ]
          }
        }
      ]
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "base_color_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "metallic_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "roughness_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "alpha_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "metallic_roughness_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "material_mesh_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "Empty when export_glb is false."
        },
        "report_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "resolution": {
          "enum": [
            512,
            1024,
            2048,
            4096
          ]
        },
        "vertices": {
          "type": "integer",
          "minimum": 1
        },
        "faces": {
          "type": "integer",
          "minimum": 1
        },
        "uv_source": {
          "enum": [
            "existing",
            "xatlas",
            "grid"
          ]
        },
        "padding_pixels": {
          "type": "integer",
          "minimum": 0,
          "maximum": 64,
          "description": "Padding actually applied; grid mode lowers it to fit its cells."
        },
        "color_source": {
          "enum": [
            "texture",
            "vertex_colors",
            "base_color_factor",
            "none"
          ]
        },
        "metallic_mode": {
          "enum": [
            "constant",
            "estimate",
            "source"
          ]
        },
        "roughness_mode": {
          "enum": [
            "estimate",
            "constant",
            "source"
          ]
        },
        "alpha_mode": {
          "enum": [
            "from_source",
            "opaque",
            "from_coverage"
          ]
        },
        "texel_coverage": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "description": "Fraction of texels covered by a triangle, before padding."
        },
        "padded_coverage": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "description": "Fraction of texels holding a value after padding."
        },
        "stamped_faces": {
          "type": "integer",
          "minimum": 0,
          "description": "Triangles smaller than a texel, forced onto a single texel."
        },
        "source_texture_size": {
          "type": "array",
          "items": {
            "type": "integer",
            "minimum": 1
          },
          "maxItems": 2
        },
        "worker_memory_bytes": {
          "type": "integer",
          "minimum": 0
        },
        "memory_measurement": {
          "type": "string"
        },
        "formulas": {
          "type": "object",
          "properties": {
            "roughness": {
              "type": "string"
            },
            "metallic": {
              "type": "string"
            },
            "cavity_delight": {
              "type": "string"
            }
          },
          "required": [
            "roughness",
            "metallic",
            "cavity_delight"
          ],
          "additionalProperties": false
        },
        "color_space_note": {
          "type": "string"
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "timings": {
          "type": "object",
          "properties": {
            "load_seconds": {
              "type": "number",
              "minimum": 0
            },
            "bake_seconds": {
              "type": "number",
              "minimum": 0
            },
            "total_seconds": {
              "type": "number",
              "minimum": 0
            }
          },
          "required": [
            "load_seconds",
            "bake_seconds",
            "total_seconds"
          ],
          "additionalProperties": false
        }
      },
      "required": [
        "base_color_file",
        "metallic_file",
        "roughness_file",
        "alpha_file",
        "metallic_roughness_file",
        "material_mesh_file",
        "report_file",
        "resolution",
        "vertices",
        "faces",
        "uv_source",
        "color_source",
        "metallic_mode",
        "roughness_mode",
        "alpha_mode",
        "padding_pixels",
        "texel_coverage",
        "padded_coverage",
        "stamped_faces",
        "source_texture_size",
        "worker_memory_bytes",
        "memory_measurement",
        "formulas",
        "color_space_note",
        "warnings",
        "timings"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 6442450944,
      "diskBytes": 1073741824
    },
    "supportedBackends": [
      "pbrbake"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Texturing",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_Trellis2Texture",
      "operation": "generate_pbr",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "mesh_inspect",
    "name": "Inspect a mesh",
    "description": "Report geometry, UV, colour source, materials and transparency of a mesh, plus the settings recommended before baking.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "minLength": 1,
          "maxLength": 1024,
          "x-cy-kind": "File",
          "description": "Mesh path inside the configured mesh root: GLB, GLTF, OBJ, PLY, STL, OFF.",
          "x-cy-ui": {
            "help": "Relative to CYTOOLS_TRELLIS2TEXTURE_MESH_ROOT; absolute paths must stay inside it."
          }
        }
      },
      "required": [
        "mesh_file"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "vertices": {
          "type": "integer",
          "minimum": 0
        },
        "faces": {
          "type": "integer",
          "minimum": 0
        },
        "geometry_count": {
          "type": "integer",
          "minimum": 1
        },
        "file_bytes": {
          "type": "integer",
          "minimum": 0
        },
        "is_watertight": {
          "type": "boolean"
        },
        "bounds": {
          "type": "array",
          "items": {
            "type": "number"
          },
          "minItems": 6,
          "maxItems": 6
        },
        "extents": {
          "type": "array",
          "items": {
            "type": "number"
          },
          "minItems": 3,
          "maxItems": 3
        },
        "has_uv": {
          "type": "boolean"
        },
        "uv_in_unit_square": {
          "type": "boolean"
        },
        "material_type": {
          "type": "string"
        },
        "color_source": {
          "enum": [
            "texture",
            "vertex_colors",
            "base_color_factor",
            "none"
          ]
        },
        "has_vertex_colors": {
          "type": "boolean"
        },
        "has_base_color_texture": {
          "type": "boolean"
        },
        "base_color_texture_size": {
          "type": "array",
          "items": {
            "type": "integer",
            "minimum": 1
          },
          "maxItems": 2
        },
        "has_metallic_roughness_texture": {
          "type": "boolean"
        },
        "has_alpha": {
          "type": "boolean"
        },
        "recommended": {
          "type": "object",
          "properties": {
            "uv_mode": {
              "enum": [
                "auto",
                "keep",
                "unwrap",
                "grid"
              ]
            },
            "resolution": {
              "enum": [
                512,
                1024,
                2048,
                4096
              ]
            },
            "alpha_mode": {
              "enum": [
                "from_source",
                "opaque",
                "from_coverage"
              ]
            }
          },
          "required": [
            "uv_mode",
            "resolution",
            "alpha_mode"
          ],
          "additionalProperties": false
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "vertices",
        "faces",
        "geometry_count",
        "file_bytes",
        "is_watertight",
        "bounds",
        "extents",
        "has_uv",
        "uv_in_unit_square",
        "material_type",
        "color_source",
        "has_vertex_colors",
        "has_base_color_texture",
        "base_color_texture_size",
        "has_metallic_roughness_texture",
        "has_alpha",
        "recommended",
        "warnings"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 2147483648
    },
    "supportedBackends": [
      "meshedit"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Inspection",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_Trellis2Texture",
      "operation": "inspect_mesh",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "image_to_mesh_triposr",
    "name": "Image to mesh (TripoSR)",
    "description": "Reconstruct one object from a single image in seconds: feed-forward NeRF then marching cubes, vertex colours or a baked texture atlas. Fast prototyping, not a measurement of the real object.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "image_file": {
          "type": "string",
          "maxLength": 1024,
          "x-cy-kind": "File",
          "description": "PNG/JPEG/WEBP inside CYTOOLS_TRIPOSR_INPUT_ROOT (default: inputs). Optional when subject_set is given."
        },
        "mc_resolution": {
          "type": "integer",
          "enum": [
            128,
            192,
            256,
            320,
            384
          ],
          "default": 256,
          "x-cy-kind": "Enum",
          "description": "Marching cubes grid resolution. Lower is faster and coarser."
        },
        "density_threshold": {
          "type": "number",
          "minimum": 1,
          "maximum": 100,
          "default": 25,
          "x-cy-kind": "Float",
          "x-cy-ui": {
            "advanced": true,
            "step": 1,
            "help": "Isosurface level in the predicted density field. Higher shrinks the surface."
          }
        },
        "chunk_size": {
          "type": "integer",
          "minimum": 0,
          "maximum": 131072,
          "default": 8192,
          "x-cy-kind": "Integer",
          "x-cy-ui": {
            "advanced": true,
            "help": "Triplane query batch. Smaller uses less VRAM and is slower; 0 disables chunking."
          }
        },
        "output_format": {
          "enum": [
            "glb",
            "obj"
          ],
          "default": "glb",
          "x-cy-kind": "Enum",
          "description": "GLB carries vertex colours. Baking a texture atlas requires obj."
        },
        "bake_texture": {
          "type": "boolean",
          "default": false,
          "description": "Bake a texture atlas with xatlas and moderngl instead of vertex colours. Needs a working OpenGL context and output_format obj."
        },
        "texture_resolution": {
          "type": "integer",
          "enum": [
            512,
            1024,
            2048
          ],
          "default": 1024,
          "x-cy-kind": "Enum",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "remove_background": {
          "type": "boolean",
          "default": true,
          "description": "Run rembg on the input. Disable only for an image that already has a clean, centred foreground."
        },
        "foreground_ratio": {
          "type": "number",
          "minimum": 0.5,
          "maximum": 1,
          "default": 0.85,
          "x-cy-kind": "Float",
          "x-cy-ui": {
            "step": 0.05
          },
          "description": "Fraction of the frame occupied by the object after cropping."
        },
        "device": {
          "enum": [
            "cuda",
            "cpu"
          ],
          "default": "cuda",
          "x-cy-kind": "Enum",
          "description": "CPU is supported by the upstream code but is far slower; it is not a validated path here."
        },
        "gpu_index": {
          "type": "integer",
          "minimum": 0,
          "maximum": 15,
          "default": 0,
          "x-cy-kind": "Integer",
          "description": "NVIDIA device index, ignored when device is cpu."
        },
        "preview_views": {
          "type": "integer",
          "minimum": 0,
          "maximum": 8,
          "default": 0,
          "x-cy-kind": "Integer",
          "description": "Number of NeRF-rendered turntable PNG previews. 0 skips rendering."
        },
        "preview_size": {
          "type": "integer",
          "enum": [
            128,
            256,
            512
          ],
          "default": 256,
          "x-cy-kind": "Enum",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "subject_set": {
          "type": "string",
          "description": "Folder produced by prepare_subject; its front cut-out replaces the image and switches the internal background removal off.",
          "x-cy-kind": "Directory",
          "default": ""
        }
      },
      "required": [],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "properties": {
              "bake_texture": {
                "const": true
              }
            },
            "required": [
              "bake_texture"
            ]
          },
          "then": {
            "properties": {
              "output_format": {
                "const": "obj"
              }
            },
            "required": [
              "output_format"
            ]
          }
        }
      ]
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "texture_file": {
          "type": "string",
          "description": "Empty string when vertex colours are used."
        },
        "preprocessed_image": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "preview_files": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "x-cy-kind": "Files"
        },
        "report_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "output_format": {
          "type": "string"
        },
        "bake_texture": {
          "type": "boolean"
        },
        "has_vertex_colors": {
          "type": "boolean"
        },
        "vertices": {
          "type": "integer",
          "minimum": 0
        },
        "faces": {
          "type": "integer",
          "minimum": 0
        },
        "mc_resolution": {
          "type": "integer",
          "minimum": 0
        },
        "density_threshold": {
          "type": "number",
          "minimum": 0
        },
        "model_id": {
          "type": "string"
        },
        "model_revision": {
          "type": "string"
        },
        "source_revision": {
          "type": "string"
        },
        "device": {
          "type": "string"
        },
        "gpu_index": {
          "type": "integer",
          "minimum": 0
        },
        "cuda_marching_cubes": {
          "type": "boolean"
        },
        "peak_vram_bytes": {
          "type": "integer",
          "minimum": 0
        },
        "load_seconds": {
          "type": "number",
          "minimum": 0
        },
        "inference_seconds": {
          "type": "number",
          "minimum": 0
        },
        "mesh_seconds": {
          "type": "number",
          "minimum": 0
        },
        "total_seconds": {
          "type": "number",
          "minimum": 0
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "mesh_file",
        "texture_file",
        "preprocessed_image",
        "preview_files",
        "report_file",
        "output_format",
        "bake_texture",
        "has_vertex_colors",
        "vertices",
        "faces",
        "mc_resolution",
        "density_threshold",
        "model_id",
        "model_revision",
        "source_revision",
        "device",
        "gpu_index",
        "cuda_marching_cubes",
        "peak_vram_bytes",
        "load_seconds",
        "inference_seconds",
        "mesh_seconds",
        "total_seconds",
        "warnings"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 8589934592,
      "vramBytes": {
        "auto": 6442450944
      },
      "diskBytes": 1073741824
    },
    "supportedBackends": [
      "triposr"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Reconstruction",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_TripoSR",
      "operation": "image_to_mesh",
      "note": "Schemas reused verbatim from the absorbed Tool, plus the optional fields listed in ADDITIONS."
    }
  },
  {
    "id": "image_to_mesh_spar3d",
    "name": "Image to mesh (SPAR3D)",
    "description": "Reconstruct one object as a textured mesh with its point cloud. The backside is inferred by the model, not measured.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "image_file": {
          "type": "string",
          "maxLength": 1024,
          "x-cy-kind": "File",
          "description": "PNG/JPEG/WEBP inside CYTOOLS_SPAR3D_INPUT_ROOT (default: inputs). Optional when subject_set is given."
        },
        "texture_resolution": {
          "type": "integer",
          "enum": [
            512,
            1024,
            2048
          ],
          "default": 1024
        },
        "remesh": {
          "enum": [
            "none",
            "triangle",
            "quad"
          ],
          "default": "none",
          "description": "GLB triangulates faces even after quad remeshing."
        },
        "target_vertices": {
          "type": "integer",
          "minimum": -1,
          "maximum": 100000,
          "default": -1,
          "anyOf": [
            {
              "const": -1
            },
            {
              "minimum": 100
            }
          ],
          "description": "Approximate remeshing vertex target; -1 preserves upstream default."
        },
        "low_vram": {
          "type": "boolean",
          "default": false
        },
        "gpu_index": {
          "type": "integer",
          "minimum": 0,
          "maximum": 15,
          "default": 0
        },
        "remove_background": {
          "type": "boolean",
          "default": true
        },
        "foreground_ratio": {
          "type": "number",
          "minimum": 1.1,
          "maximum": 2,
          "default": 1.3
        },
        "seed": {
          "type": "integer",
          "minimum": 0,
          "maximum": 2147483647,
          "default": 42
        },
        "subject_set": {
          "type": "string",
          "description": "Folder produced by prepare_subject; its front cut-out replaces the image and switches the internal background removal off.",
          "x-cy-kind": "Directory",
          "default": ""
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "point_cloud_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "preprocessed_image": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "report_file": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "remesh": {
          "type": "string"
        },
        "export_topology": {
          "type": "string"
        },
        "model_id": {
          "type": "string"
        },
        "model_revision": {
          "type": "string"
        },
        "source_revision": {
          "type": "string"
        },
        "vertices": {
          "type": "integer",
          "minimum": 0
        },
        "faces": {
          "type": "integer",
          "minimum": 0
        },
        "seed": {
          "type": "integer",
          "minimum": 0
        },
        "gpu_index": {
          "type": "integer",
          "minimum": 0
        },
        "peak_vram_bytes": {
          "type": "integer",
          "minimum": 0
        },
        "load_seconds": {
          "type": "number",
          "minimum": 0
        },
        "total_seconds": {
          "type": "number",
          "minimum": 0
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "mesh_file",
        "point_cloud_file",
        "preprocessed_image",
        "report_file",
        "remesh",
        "export_topology",
        "model_id",
        "model_revision",
        "source_revision",
        "vertices",
        "faces",
        "seed",
        "gpu_index",
        "peak_vram_bytes",
        "load_seconds",
        "total_seconds",
        "warnings"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 12884901888,
      "vramBytes": {
        "auto": 8589934592
      },
      "diskBytes": 2147483648
    },
    "supportedBackends": [
      "spar3d"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Reconstruction",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_SPAR3D",
      "operation": "image_to_mesh",
      "note": "Schemas reused verbatim from the absorbed Tool, plus the optional fields listed in ADDITIONS."
    }
  },
  {
    "id": "photos_to_mesh",
    "name": "Image or photos to a textured mesh (LocalMesh)",
    "description": "LocalMesh: one image, or four photographs of the same subject, to a textured GLB. The TRELLIS.2 model generates the shape; the mesh is then cleaned, remeshed and decimated, and its PBR texture is generated for that final mesh, with a baked normal map. Local CUDA inference.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mode": {
          "type": "string",
          "title": "Input mode",
          "enum": [
            "single",
            "four"
          ],
          "default": "single"
        },
        "front": {
          "type": "string",
          "title": "Front image",
          "default": "",
          "maxLength": 1024,
          "x-cy-kind": "File",
          "description": "Image path: absolute local path or relative to data/inputs. Automatically copied into the private job workspace; no manual import required. PNG/JPEG/WebP, at most 32 MiB and 40 megapixels. Optional when subject_set is given."
        },
        "right": {
          "type": "string",
          "title": "Right image",
          "default": "",
          "maxLength": 1024,
          "x-cy-kind": "File",
          "description": "Image path: absolute local path or relative to data/inputs. Automatically copied into the private job workspace; no manual import required. PNG/JPEG/WebP, at most 32 MiB and 40 megapixels."
        },
        "left": {
          "type": "string",
          "title": "Left image",
          "default": "",
          "maxLength": 1024,
          "x-cy-kind": "File",
          "description": "Image path: absolute local path or relative to data/inputs. Automatically copied into the private job workspace; no manual import required. PNG/JPEG/WebP, at most 32 MiB and 40 megapixels."
        },
        "back": {
          "type": "string",
          "title": "Back image",
          "default": "",
          "maxLength": 1024,
          "x-cy-kind": "File",
          "description": "Image path: absolute local path or relative to data/inputs. Automatically copied into the private job workspace; no manual import required. PNG/JPEG/WebP, at most 32 MiB and 40 megapixels."
        },
        "tier": {
          "type": "string",
          "title": "Quality",
          "default": "standard",
          "enum": [
            "draft",
            "standard",
            "high",
            "max"
          ],
          "description": "draft: 512 grid, 80 000 faces, 2K atlas, to judge the shape. standard: 1024 grid, 150 000 faces, 4K atlas. high: 1024 grid, 16 passes, 250 000 faces, 4K atlas. max: 1536 grid, 400 000 faces, 8K atlas; needs a 24 GB card, and with four photos it uses the older view mixer because the four-view models stop at 1024."
        },
        "seed": {
          "type": "integer",
          "title": "Seed (-1 = random)",
          "default": -1,
          "minimum": -1,
          "maximum": 2147483647
        },
        "gpu": {
          "type": "integer",
          "title": "GPU index",
          "default": 0,
          "minimum": 0,
          "maximum": 15
        },
        "sampler": {
          "type": "string",
          "title": "Sampler",
          "enum": [
            "recipe",
            "euler",
            "heun",
            "rk4",
            "rk5"
          ],
          "default": "recipe"
        },
        "transparency": {
          "type": "string",
          "title": "Transparency",
          "enum": [
            "auto",
            "opaque",
            "mask",
            "blend"
          ],
          "default": "auto"
        },
        "up_axis": {
          "type": "string",
          "title": "Up axis",
          "enum": [
            "y",
            "z"
          ],
          "default": "y"
        },
        "texture_size": {
          "type": "integer",
          "title": "Texture size (0 = recipe)",
          "enum": [
            0,
            1024,
            2048,
            4096
          ],
          "default": 0
        },
        "target_faces": {
          "type": "integer",
          "title": "Target faces (0 = recipe)",
          "default": 0,
          "minimum": 0,
          "maximum": 400000
        },
        "real_size_mm": {
          "type": "number",
          "title": "Real size in mm (0 = native)",
          "default": 0,
          "minimum": 0,
          "maximum": 100000
        },
        "fidelity": {
          "type": "number",
          "title": "Shape guidance (0 = recipe)",
          "default": 0,
          "minimum": 0,
          "maximum": 20
        },
        "tex_guidance": {
          "type": "number",
          "title": "Texture guidance (0 = recipe)",
          "default": 0,
          "minimum": 0,
          "maximum": 20
        },
        "steps_structure": {
          "type": "integer",
          "title": "Steps Structure (0 = recipe)",
          "default": 0,
          "minimum": 0,
          "maximum": 100
        },
        "steps_shape": {
          "type": "integer",
          "title": "Steps Shape (0 = recipe)",
          "default": 0,
          "minimum": 0,
          "maximum": 100
        },
        "steps_texture": {
          "type": "integer",
          "title": "Steps Texture (0 = recipe)",
          "default": 0,
          "minimum": 0,
          "maximum": 100
        },
        "bake_normal_map": {
          "type": "boolean",
          "title": "Bake normal map",
          "default": true
        },
        "origin_at_base": {
          "type": "boolean",
          "title": "Origin at base",
          "default": true
        },
        "remove_floaters": {
          "type": "boolean",
          "title": "Remove floaters",
          "default": true
        },
        "fill_holes": {
          "type": "boolean",
          "title": "Fill holes",
          "default": true
        },
        "keep_input_copies": {
          "type": "boolean",
          "title": "Keep input copies after processing",
          "default": false,
          "description": "By default private input copies are deleted after the worker stops, including failure/cancellation. Enable only to retain them for debugging. Original files and generated outputs are never deleted."
        },
        "subject_set": {
          "type": "string",
          "description": "Folder produced by prepare_subject. Its cut-outs are used as the views, so the subject is segmented once for the whole workflow instead of once per backend.",
          "x-cy-kind": "Directory",
          "default": ""
        }
      },
      "required": [],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "properties": {
              "mode": {
                "const": "four"
              },
              "subject_set": {
                "maxLength": 0
              }
            },
            "required": [
              "mode"
            ]
          },
          "then": {
            "required": [
              "right",
              "left",
              "back"
            ],
            "properties": {
              "right": {
                "minLength": 1
              },
              "left": {
                "minLength": 1
              },
              "back": {
                "minLength": 1
              }
            }
          }
        }
      ]
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "file": {
          "type": "string"
        },
        "mimeType": {
          "type": "string"
        },
        "report": {
          "type": "string"
        },
        "thumbnail": {
          "type": "string"
        },
        "seed": {
          "type": "integer"
        },
        "faces": {
          "type": "integer"
        },
        "vertices": {
          "type": "integer"
        },
        "seconds": {
          "type": "number"
        },
        "peak_vram_gb": {
          "type": "number"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "grid_resolution": {
          "type": "integer",
          "description": "Grid the shape was really sampled on. The 1536 cascade lowers it by steps of 128 when the object has more tokens than the card allows."
        },
        "token_cap": {
          "type": "integer",
          "description": "Token ceiling applied, taken on the memory available at the start of the job."
        }
      },
      "required": [
        "file",
        "mimeType",
        "report",
        "thumbnail",
        "seed",
        "faces",
        "vertices",
        "seconds",
        "peak_vram_gb",
        "notes"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 17179869184,
      "vramBytes": {
        "auto": 10737418240
      },
      "diskBytes": 4294967296
    },
    "supportedBackends": [
      "trellis"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Reconstruction",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_LocalMesh",
      "operation": "generate",
      "note": "Schemas reused verbatim from the absorbed Tool, plus the optional fields listed in ADDITIONS."
    }
  },
  {
    "id": "construct_proxy",
    "name": "Construct a proxy mesh from pictures",
    "description": "Build a simple, clean, mostly hard-surface proxy mesh (lofted cross-sections, extruded polygons, boxes, cylinders) from one or several pictures of the same object, and project the pictures on it. AI models only supply masks, relative depth, camera poses and optional synthetic views.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "images": {
          "type": "array",
          "minItems": 1,
          "maxItems": 12,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "image"
            ],
            "properties": {
              "image": {
                "type": "string",
                "x-cy-kind": "File",
                "description": "Picture of the object (PNG, JPEG, WebP, BMP, TIFF; 64 MiB max). An absolute path on the Tool host is accepted and imported automatically into the private job workspace; an alpha channel is used as the object mask."
              },
              "label": {
                "type": "string",
                "enum": [
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Back",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "description": "Optional human view label. Internally converted to continuous angles. For Top/Bottom the in-plane orientation is searched automatically unless azimuth is given."
              },
              "azimuth": {
                "type": "number",
                "minimum": -360,
                "maximum": 360,
                "description": "Degrees around the vertical axis: 0 = camera in front of the object, 90 = camera on the object's right side, 180 = behind. Overrides label."
              },
              "elevation": {
                "type": "number",
                "minimum": -90,
                "maximum": 90,
                "description": "Degrees above (+) or below (-) the horizontal plane."
              },
              "roll": {
                "type": "number",
                "minimum": -180,
                "maximum": 180,
                "description": "Camera roll in degrees, 0 when the horizon is level."
              },
              "fov": {
                "type": "number",
                "minimum": 0,
                "maximum": 120,
                "description": "Field of view of the FULL picture along its longest side, in degrees. 0 = orthographic drawing. Default 35."
              },
              "weight": {
                "type": "number",
                "minimum": 0.05,
                "maximum": 1,
                "description": "Confidence weight of this real view (default 1.0)."
              },
              "mask": {
                "type": "string",
                "x-cy-kind": "File",
                "description": "Optional object mask (white = object). Replaces automatic segmentation for this picture."
              },
              "box": {
                "type": "array",
                "items": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                },
                "minItems": 4,
                "maxItems": 4,
                "description": "Optional SAM prompt box [x0, y0, x1, y1] normalised to the picture, when the object is not the salient central subject."
              }
            }
          },
          "description": "One to twelve real pictures of the SAME object. Real pictures always win over synthetic data."
        },
        "generated_views": {
          "type": "array",
          "maxItems": 12,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "image",
              "relative_azimuth",
              "elevation"
            ],
            "properties": {
              "image": {
                "type": "string",
                "x-cy-kind": "File",
                "description": "Synthetic view produced by a novel-view model (Zero123++, SyncDreamer, Wonder3D...). Never trusted like a photograph."
              },
              "source": {
                "type": "integer",
                "minimum": 0,
                "default": 0,
                "description": "Index in `images` of the real picture the view was generated from."
              },
              "relative_azimuth": {
                "type": "number",
                "minimum": -360,
                "maximum": 360,
                "description": "Requested azimuth relative to the source picture, degrees."
              },
              "elevation": {
                "type": "number",
                "minimum": -90,
                "maximum": 90,
                "description": "Requested absolute elevation, degrees."
              },
              "fov": {
                "type": "number",
                "minimum": 0,
                "maximum": 120,
                "default": 30,
                "description": "Field of view of the generator camera (Zero123++ v1.2: 30)."
              },
              "weight": {
                "type": "number",
                "minimum": 0.05,
                "maximum": 0.9,
                "description": "Weight of this synthetic view (default generated_view_weight)."
              },
              "mask": {
                "type": "string",
                "x-cy-kind": "File",
                "description": "Optional mask of the synthetic view."
              }
            }
          },
          "default": [],
          "description": "Optional synthetic views with their requested poses. They only vote with a reduced weight and can never carve away what a real picture shows."
        },
        "segmentation_model": {
          "type": "string",
          "enum": [
            "auto",
            "none",
            "sam2.1-hiera-tiny",
            "sam2.1-hiera-small",
            "sam2.1-hiera-base-plus",
            "sam2.1-hiera-large"
          ],
          "default": "auto",
          "description": "SAM 2.1 checkpoint for the object mask. auto = preferred installed model, else classical segmentation (alpha / plain background / GrabCut). none = classical only."
        },
        "depth_model": {
          "type": "string",
          "enum": [
            "auto",
            "none",
            "depth-anything-v2-small",
            "depth-anything-v2-base",
            "depth-anything-v2-large"
          ],
          "default": "auto",
          "description": "Depth Anything V2 checkpoint (relative depth, low-confidence cue). Base and Large are CC-BY-NC-4.0 and require a personal licence acceptance."
        },
        "camera_model": {
          "type": "string",
          "enum": [
            "auto",
            "none",
            "perspective-fields-paramnet-360cities"
          ],
          "default": "auto",
          "description": "Perspective Fields (Paramnet-360Cities-edina-centered): roll, pitch (elevation = -pitch) and field of view of each real picture. Applied only to values the user did not give and only when the picture shows a scene; on a cut-out object the cue is reported but not used. Adobe Research License, non-commercial: personal acceptance required."
        },
        "device": {
          "type": "string",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "default": "auto",
          "description": "Device of the AI understanding stage. auto = CUDA when PyTorch sees it, else CPU. The fitting engine always runs on the CPU."
        },
        "view_synthesis": {
          "type": "string",
          "enum": [
            "off",
            "auto",
            "always"
          ],
          "default": "auto",
          "description": "Missing-view generation with Zero123++ v1.2 (six views at known poses from one real picture, CUDA only). auto = only when the Real Coverage Score is below synthesis_coverage_threshold and the model is installed; always = generate or fail; off = never. Generated views vote with generated_view_weight and never override a real picture."
        },
        "view_synthesis_model": {
          "type": "string",
          "enum": [
            "auto",
            "zero123plus-v1.2",
            "wonder3d-v1.0",
            "syncdreamer"
          ],
          "default": "auto",
          "description": "Missing-view generator. auto = first installed of Zero123++ v1.2 (6 views, absolute elevations +20/-10, FOV 30), Wonder3D v1.0 (6 orthographic views in the frame of the input picture, colour + normals) and SyncDreamer (16 views at a fixed elevation of 30 degrees). Wonder3D and SyncDreamer run in their own environment and pinned source checkout (Installation tab). All need a CUDA GPU."
        },
        "synthesis_source": {
          "type": "integer",
          "minimum": -1,
          "maximum": 11,
          "default": -1,
          "description": "Index in `images` of the picture given to Zero123++. -1 = first picture that is not a top/bottom view."
        },
        "synthesis_steps": {
          "type": "integer",
          "minimum": 5,
          "maximum": 200,
          "description": "Diffusion steps of the generator. Omitted = its own default (Zero123++ 36, Wonder3D 50, SyncDreamer 50)."
        },
        "synthesis_seed": {
          "type": "integer",
          "minimum": 0,
          "maximum": 2147483647,
          "default": 0,
          "description": "Zero123++ random seed. The same seed, weights and runtime give the same views; bit-exact reproduction across GPUs is not promised."
        },
        "synthesis_guidance": {
          "type": "number",
          "minimum": 1,
          "maximum": 10,
          "description": "Classifier-free guidance scale. Omitted = the generator default (Zero123++ 4.0, Wonder3D 3.0, SyncDreamer 2.0)."
        },
        "synthesis_coverage_threshold": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.6,
          "description": "view_synthesis = auto generates views when the Real Coverage Score is below this value."
        },
        "symmetry": {
          "type": "string",
          "enum": [
            "Off",
            "Auto",
            "Force X",
            "Force Y",
            "Force Z"
          ],
          "default": "Auto",
          "description": "Mirror plane normal. Auto measures bilateral symmetry (normal = Z, left/right) from several views, or assumes it for a single picture. Force X = front/back, Force Y = top/bottom, Force Z = left/right."
        },
        "use_depth": {
          "type": "boolean",
          "default": true,
          "description": "Use the depth maps for pose estimation and concavity carving."
        },
        "register_views": {
          "type": "boolean",
          "default": true,
          "description": "Classical registration of real views (OpenCV SIFT + essential matrix) for pictures without a pose."
        },
        "refine_poses": {
          "type": "boolean",
          "default": true,
          "description": "Refine unposed views by silhouette coherence."
        },
        "default_azimuth": {
          "type": "number",
          "minimum": -360,
          "maximum": 360,
          "default": 35,
          "description": "Azimuth assumed when nothing else is known (degrees)."
        },
        "default_elevation": {
          "type": "number",
          "minimum": -90,
          "maximum": 90,
          "default": 12,
          "description": "Elevation assumed when nothing else is known (degrees)."
        },
        "default_fov": {
          "type": "number",
          "minimum": 0,
          "maximum": 120,
          "default": 35,
          "description": "Field of view assumed for pictures without one (degrees, 0 = orthographic)."
        },
        "real_view_weight": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 1,
          "default": 1.0,
          "description": "Weight of real pictures."
        },
        "generated_view_weight": {
          "type": "number",
          "minimum": 0.05,
          "maximum": 0.9,
          "default": 0.45,
          "description": "Weight of synthetic views (recommended 0.3 to 0.6)."
        },
        "mirrored_view_weight": {
          "type": "number",
          "minimum": 0.05,
          "maximum": 1,
          "default": 0.8,
          "description": "Weight of mirrored real views, multiplied by the symmetry confidence."
        },
        "single_view_symmetry_confidence": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.5,
          "description": "Confidence of the assumed symmetry when it cannot be measured."
        },
        "symmetry_threshold": {
          "type": "number",
          "minimum": 0.5,
          "maximum": 1,
          "default": 0.93,
          "description": "Auto symmetry: minimal ratio of silhouette coherence with/without mirrored views."
        },
        "depth_margin": {
          "type": "number",
          "minimum": 0.02,
          "maximum": 0.5,
          "default": 0.12,
          "description": "Depth carving safety margin, fraction of the object size."
        },
        "complexity": {
          "type": "string",
          "enum": [
            "UltraSimple",
            "Simple",
            "Medium"
          ],
          "default": "Simple",
          "description": "Budget preset. UltraSimple: 2-4 sections, about 20-100 triangles. Simple: 4-8 sections, 100-500. Medium: 8-16 sections, 500-2000. Targets, not hard limits."
        },
        "main_axis": {
          "type": "string",
          "enum": [
            "Auto",
            "X",
            "Y",
            "Z"
          ],
          "default": "Auto",
          "description": "Axis of the main loft. X = front/back, Y = up, Z = left/right."
        },
        "max_sections": {
          "type": "integer",
          "minimum": 2,
          "maximum": 32,
          "description": "Override: maximum cross-sections of the main loft."
        },
        "section_vertices": {
          "type": "integer",
          "enum": [
            4,
            6,
            8,
            12,
            16
          ],
          "description": "Override: vertices per rounded cross-section (box sections always use 4)."
        },
        "max_primitives": {
          "type": "integer",
          "minimum": 0,
          "maximum": 40,
          "description": "Override: maximum fitted components besides the main body (a mirrored pair counts once)."
        },
        "max_polygon_vertices": {
          "type": "integer",
          "minimum": 3,
          "maximum": 12,
          "description": "Override: maximum outline vertices of an extruded polygon."
        },
        "grid_resolution": {
          "type": "integer",
          "minimum": 48,
          "maximum": 192,
          "description": "Override: support volume resolution per axis (RAM grows with the cube)."
        },
        "min_part_volume": {
          "type": "number",
          "minimum": 0.0005,
          "maximum": 0.2,
          "description": "Override: smallest component kept, as a fraction of the support volume."
        },
        "unobserved_extent_ratio": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 4,
          "default": 1.0,
          "description": "When no picture limits the object along an axis (single front view, two opposite views), its extent on that axis is assumed to be this ratio times the largest observed dimension. The report lists every assumed axis."
        },
        "body_window": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 0.8,
          "default": 0.35,
          "description": "Appendages shorter than this fraction of the main axis are separated from the body."
        },
        "min_gain": {
          "type": "number",
          "minimum": 0,
          "maximum": 0.2,
          "default": 0.004,
          "description": "Progressive optimisation: a section or component is kept only if FitScore improves by more than this."
        },
        "split_below": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.5,
          "description": "A component fitted below this volumetric IoU is split (plate peeling) and refitted."
        },
        "snap_angle": {
          "type": "number",
          "minimum": 0,
          "maximum": 30,
          "default": 8,
          "description": "Hard-surface snapping: directions and outline edges closer than this to an axis become exactly parallel/perpendicular (degrees). 0 disables."
        },
        "thin_as_planes": {
          "type": "boolean",
          "default": false,
          "description": "Represent one-voxel-thin surfaces as zero-thickness double-sided Plane primitives."
        },
        "min_thickness_ratio": {
          "type": "number",
          "minimum": 0.005,
          "maximum": 0.5,
          "default": 0.04,
          "description": "Thinnest allowed plate, relative to its largest outline span."
        },
        "refine_passes": {
          "type": "integer",
          "minimum": 0,
          "maximum": 6,
          "default": 2,
          "description": "Coordinate-descent passes of the final silhouette refinement."
        },
        "part_triangle_penalty": {
          "type": "number",
          "minimum": 0,
          "maximum": 0.02,
          "default": 0.0015,
          "description": "Per-triangle penalty when choosing the primitive type of a component."
        },
        "fit_weights": {
          "type": "object",
          "additionalProperties": false,
          "description": "FitScore weights. Defaults: silhouette 1.0, depth 0.25, edge 0.35, multiview 0.4, symmetry 0.15, complexity_primitive 0.004, complexity_triangle 0.002 (per 100 triangles).",
          "properties": {
            "silhouette": {
              "type": "number",
              "minimum": 0,
              "maximum": 10
            },
            "depth": {
              "type": "number",
              "minimum": 0,
              "maximum": 10
            },
            "edge": {
              "type": "number",
              "minimum": 0,
              "maximum": 10
            },
            "multiview": {
              "type": "number",
              "minimum": 0,
              "maximum": 10
            },
            "symmetry": {
              "type": "number",
              "minimum": 0,
              "maximum": 10
            },
            "complexity_primitive": {
              "type": "number",
              "minimum": 0,
              "maximum": 10
            },
            "complexity_triangle": {
              "type": "number",
              "minimum": 0,
              "maximum": 10
            }
          }
        },
        "texture_resolution": {
          "type": "integer",
          "enum": [
            256,
            512,
            1024,
            2048,
            4096
          ],
          "default": 1024,
          "description": "BaseColor atlas size in pixels (square)."
        },
        "texture_padding": {
          "type": "integer",
          "minimum": 1,
          "maximum": 16,
          "default": 4,
          "description": "xatlas chart padding in pixels."
        },
        "texture_blend": {
          "type": "string",
          "enum": [
            "best",
            "blend"
          ],
          "default": "best",
          "description": "best = best camera per face. blend = weighted multi-view blend of the best cameras."
        },
        "blend_views": {
          "type": "integer",
          "minimum": 2,
          "maximum": 6,
          "default": 3,
          "description": "Cameras mixed per face when texture_blend = blend."
        },
        "visibility_resolution": {
          "type": "integer",
          "enum": [
            256,
            384,
            512,
            768
          ],
          "default": 384,
          "description": "Depth-buffer size of the occlusion test."
        },
        "min_facing": {
          "type": "number",
          "minimum": 0,
          "maximum": 0.9,
          "default": 0.12,
          "description": "A camera may texture a face only when cos(angle) exceeds this."
        },
        "real_view_bonus": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 1,
          "default": 1.0,
          "description": "TextureViewScore factor of real pictures."
        },
        "mirrored_view_bonus": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.55,
          "description": "TextureViewScore factor of mirrored real pictures."
        },
        "generated_view_bonus": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.3,
          "description": "TextureViewScore factor of synthetic views."
        },
        "target_size": {
          "type": "number",
          "exclusiveMinimum": 0,
          "maximum": 10000,
          "default": 1.0,
          "description": "Largest dimension of the exported mesh, in glTF units (metres). Relative proportions only: no absolute scale is recovered from pictures."
        },
        "weld_tolerance": {
          "type": "number",
          "minimum": 0,
          "maximum": 0.01,
          "default": 0.0001,
          "description": "Vertex welding distance of proxy_geometry.obj, relative to target_size."
        }
      },
      "required": [
        "images"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "Merged textured proxy (binary glTF, front +Z, up +Y). Internal faces removed. Input of any mesh Tool.",
          "contentMediaType": "model/gltf-binary"
        },
        "parts_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "Separated parts: one named node per primitive, same atlas.",
          "contentMediaType": "model/gltf-binary"
        },
        "geometry_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "Welded geometry only (OBJ, no UV).",
          "contentMediaType": "model/obj"
        },
        "texture_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "BaseColor atlas (PNG).",
          "contentMediaType": "image/png"
        },
        "triangles": {
          "type": "integer"
        },
        "components": {
          "type": "integer"
        },
        "fit_score": {
          "type": "number"
        },
        "silhouette_agreement": {
          "type": "number",
          "description": "Weighted silhouette IoU over all views."
        },
        "report_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "JSON report: views, poses, coverage, scores, primitives, optimisation trace, texture sources.",
          "contentMediaType": "application/json"
        },
        "preview_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "PNG contact sheet: mask (green), support volume (yellow), proxy outline (red) for every view.",
          "contentMediaType": "image/png"
        },
        "real_view_count": {
          "type": "integer"
        },
        "generated_view_count": {
          "type": "integer"
        },
        "real_coverage_score": {
          "type": "number",
          "description": "Real Coverage Score, 0..1 over the view sphere."
        },
        "expected_reconstruction_confidence": {
          "type": "number",
          "description": "0..1; capped at 0.5 for a single picture."
        },
        "symmetry_axis": {
          "type": "string"
        },
        "is_hypothesis": {
          "type": "boolean",
          "description": "True when only one real picture was available."
        },
        "missing_views": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "understanding": {
          "type": "object",
          "description": "Models and device actually used, measured peak VRAM."
        }
      },
      "required": [
        "mesh_file",
        "parts_file",
        "geometry_file",
        "texture_file",
        "report_file",
        "preview_file",
        "triangles",
        "components"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 12884901888,
      "vramBytes": {
        "auto": 6442450944
      },
      "diskBytes": 2147483648
    },
    "supportedBackends": [
      "proxyfit"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Reconstruction",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_MeshConstruct",
      "operation": "construct_mesh",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "analyze_views",
    "name": "Analyse a set of pictures",
    "description": "Pre-flight for a reconstruction: segmentation, view poses, same-object check, coverage map and the list of viewpoints that are missing.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "images": {
          "type": "array",
          "minItems": 1,
          "maxItems": 12,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "image"
            ],
            "properties": {
              "image": {
                "type": "string",
                "x-cy-kind": "File",
                "description": "Picture of the object (PNG, JPEG, WebP, BMP, TIFF; 64 MiB max). An absolute path on the Tool host is accepted and imported automatically into the private job workspace; an alpha channel is used as the object mask."
              },
              "label": {
                "type": "string",
                "enum": [
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Back",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "description": "Optional human view label. Internally converted to continuous angles. For Top/Bottom the in-plane orientation is searched automatically unless azimuth is given."
              },
              "azimuth": {
                "type": "number",
                "minimum": -360,
                "maximum": 360,
                "description": "Degrees around the vertical axis: 0 = camera in front of the object, 90 = camera on the object's right side, 180 = behind. Overrides label."
              },
              "elevation": {
                "type": "number",
                "minimum": -90,
                "maximum": 90,
                "description": "Degrees above (+) or below (-) the horizontal plane."
              },
              "roll": {
                "type": "number",
                "minimum": -180,
                "maximum": 180,
                "description": "Camera roll in degrees, 0 when the horizon is level."
              },
              "fov": {
                "type": "number",
                "minimum": 0,
                "maximum": 120,
                "description": "Field of view of the FULL picture along its longest side, in degrees. 0 = orthographic drawing. Default 35."
              },
              "weight": {
                "type": "number",
                "minimum": 0.05,
                "maximum": 1,
                "description": "Confidence weight of this real view (default 1.0)."
              },
              "mask": {
                "type": "string",
                "x-cy-kind": "File",
                "description": "Optional object mask (white = object). Replaces automatic segmentation for this picture."
              },
              "box": {
                "type": "array",
                "items": {
                  "type": "number",
                  "minimum": 0,
                  "maximum": 1
                },
                "minItems": 4,
                "maxItems": 4,
                "description": "Optional SAM prompt box [x0, y0, x1, y1] normalised to the picture, when the object is not the salient central subject."
              }
            }
          },
          "description": "One to twelve real pictures of the SAME object. Real pictures always win over synthetic data."
        },
        "generated_views": {
          "type": "array",
          "maxItems": 12,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": [
              "image",
              "relative_azimuth",
              "elevation"
            ],
            "properties": {
              "image": {
                "type": "string",
                "x-cy-kind": "File",
                "description": "Synthetic view produced by a novel-view model (Zero123++, SyncDreamer, Wonder3D...). Never trusted like a photograph."
              },
              "source": {
                "type": "integer",
                "minimum": 0,
                "default": 0,
                "description": "Index in `images` of the real picture the view was generated from."
              },
              "relative_azimuth": {
                "type": "number",
                "minimum": -360,
                "maximum": 360,
                "description": "Requested azimuth relative to the source picture, degrees."
              },
              "elevation": {
                "type": "number",
                "minimum": -90,
                "maximum": 90,
                "description": "Requested absolute elevation, degrees."
              },
              "fov": {
                "type": "number",
                "minimum": 0,
                "maximum": 120,
                "default": 30,
                "description": "Field of view of the generator camera (Zero123++ v1.2: 30)."
              },
              "weight": {
                "type": "number",
                "minimum": 0.05,
                "maximum": 0.9,
                "description": "Weight of this synthetic view (default generated_view_weight)."
              },
              "mask": {
                "type": "string",
                "x-cy-kind": "File",
                "description": "Optional mask of the synthetic view."
              }
            }
          },
          "default": [],
          "description": "Optional synthetic views with their requested poses. They only vote with a reduced weight and can never carve away what a real picture shows."
        },
        "segmentation_model": {
          "type": "string",
          "enum": [
            "auto",
            "none",
            "sam2.1-hiera-tiny",
            "sam2.1-hiera-small",
            "sam2.1-hiera-base-plus",
            "sam2.1-hiera-large"
          ],
          "default": "auto",
          "description": "SAM 2.1 checkpoint for the object mask. auto = preferred installed model, else classical segmentation (alpha / plain background / GrabCut). none = classical only."
        },
        "depth_model": {
          "type": "string",
          "enum": [
            "auto",
            "none",
            "depth-anything-v2-small",
            "depth-anything-v2-base",
            "depth-anything-v2-large"
          ],
          "default": "auto",
          "description": "Depth Anything V2 checkpoint (relative depth, low-confidence cue). Base and Large are CC-BY-NC-4.0 and require a personal licence acceptance."
        },
        "camera_model": {
          "type": "string",
          "enum": [
            "auto",
            "none",
            "perspective-fields-paramnet-360cities"
          ],
          "default": "auto",
          "description": "Perspective Fields (Paramnet-360Cities-edina-centered): roll, pitch (elevation = -pitch) and field of view of each real picture. Applied only to values the user did not give and only when the picture shows a scene; on a cut-out object the cue is reported but not used. Adobe Research License, non-commercial: personal acceptance required."
        },
        "device": {
          "type": "string",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "default": "auto",
          "description": "Device of the AI understanding stage. auto = CUDA when PyTorch sees it, else CPU. The fitting engine always runs on the CPU."
        },
        "view_synthesis": {
          "type": "string",
          "enum": [
            "off",
            "auto",
            "always"
          ],
          "default": "auto",
          "description": "Missing-view generation with Zero123++ v1.2 (six views at known poses from one real picture, CUDA only). auto = only when the Real Coverage Score is below synthesis_coverage_threshold and the model is installed; always = generate or fail; off = never. Generated views vote with generated_view_weight and never override a real picture."
        },
        "view_synthesis_model": {
          "type": "string",
          "enum": [
            "auto",
            "zero123plus-v1.2",
            "wonder3d-v1.0",
            "syncdreamer"
          ],
          "default": "auto",
          "description": "Missing-view generator. auto = first installed of Zero123++ v1.2 (6 views, absolute elevations +20/-10, FOV 30), Wonder3D v1.0 (6 orthographic views in the frame of the input picture, colour + normals) and SyncDreamer (16 views at a fixed elevation of 30 degrees). Wonder3D and SyncDreamer run in their own environment and pinned source checkout (Installation tab). All need a CUDA GPU."
        },
        "synthesis_source": {
          "type": "integer",
          "minimum": -1,
          "maximum": 11,
          "default": -1,
          "description": "Index in `images` of the picture given to Zero123++. -1 = first picture that is not a top/bottom view."
        },
        "synthesis_steps": {
          "type": "integer",
          "minimum": 5,
          "maximum": 200,
          "description": "Diffusion steps of the generator. Omitted = its own default (Zero123++ 36, Wonder3D 50, SyncDreamer 50)."
        },
        "synthesis_seed": {
          "type": "integer",
          "minimum": 0,
          "maximum": 2147483647,
          "default": 0,
          "description": "Zero123++ random seed. The same seed, weights and runtime give the same views; bit-exact reproduction across GPUs is not promised."
        },
        "synthesis_guidance": {
          "type": "number",
          "minimum": 1,
          "maximum": 10,
          "description": "Classifier-free guidance scale. Omitted = the generator default (Zero123++ 4.0, Wonder3D 3.0, SyncDreamer 2.0)."
        },
        "synthesis_coverage_threshold": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.6,
          "description": "view_synthesis = auto generates views when the Real Coverage Score is below this value."
        },
        "symmetry": {
          "type": "string",
          "enum": [
            "Off",
            "Auto",
            "Force X",
            "Force Y",
            "Force Z"
          ],
          "default": "Auto",
          "description": "Mirror plane normal. Auto measures bilateral symmetry (normal = Z, left/right) from several views, or assumes it for a single picture. Force X = front/back, Force Y = top/bottom, Force Z = left/right."
        },
        "use_depth": {
          "type": "boolean",
          "default": true,
          "description": "Use the depth maps for pose estimation and concavity carving."
        },
        "register_views": {
          "type": "boolean",
          "default": true,
          "description": "Classical registration of real views (OpenCV SIFT + essential matrix) for pictures without a pose."
        },
        "refine_poses": {
          "type": "boolean",
          "default": true,
          "description": "Refine unposed views by silhouette coherence."
        },
        "default_azimuth": {
          "type": "number",
          "minimum": -360,
          "maximum": 360,
          "default": 35,
          "description": "Azimuth assumed when nothing else is known (degrees)."
        },
        "default_elevation": {
          "type": "number",
          "minimum": -90,
          "maximum": 90,
          "default": 12,
          "description": "Elevation assumed when nothing else is known (degrees)."
        },
        "default_fov": {
          "type": "number",
          "minimum": 0,
          "maximum": 120,
          "default": 35,
          "description": "Field of view assumed for pictures without one (degrees, 0 = orthographic)."
        },
        "real_view_weight": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 1,
          "default": 1.0,
          "description": "Weight of real pictures."
        },
        "generated_view_weight": {
          "type": "number",
          "minimum": 0.05,
          "maximum": 0.9,
          "default": 0.45,
          "description": "Weight of synthetic views (recommended 0.3 to 0.6)."
        },
        "mirrored_view_weight": {
          "type": "number",
          "minimum": 0.05,
          "maximum": 1,
          "default": 0.8,
          "description": "Weight of mirrored real views, multiplied by the symmetry confidence."
        },
        "single_view_symmetry_confidence": {
          "type": "number",
          "minimum": 0,
          "maximum": 1,
          "default": 0.5,
          "description": "Confidence of the assumed symmetry when it cannot be measured."
        },
        "symmetry_threshold": {
          "type": "number",
          "minimum": 0.5,
          "maximum": 1,
          "default": 0.93,
          "description": "Auto symmetry: minimal ratio of silhouette coherence with/without mirrored views."
        },
        "depth_margin": {
          "type": "number",
          "minimum": 0.02,
          "maximum": 0.5,
          "default": 0.12,
          "description": "Depth carving safety margin, fraction of the object size."
        },
        "complexity": {
          "type": "string",
          "enum": [
            "UltraSimple",
            "Simple",
            "Medium"
          ],
          "default": "Simple",
          "description": "Budget preset. UltraSimple: 2-4 sections, about 20-100 triangles. Simple: 4-8 sections, 100-500. Medium: 8-16 sections, 500-2000. Targets, not hard limits."
        }
      },
      "required": [
        "images"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "report_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "JSON report: views, poses, coverage, scores, primitives, optimisation trace, texture sources.",
          "contentMediaType": "application/json"
        },
        "preview_file": {
          "type": "string",
          "x-cy-kind": "File",
          "description": "PNG contact sheet: mask (green), support volume (yellow), proxy outline (red) for every view.",
          "contentMediaType": "image/png"
        },
        "real_view_count": {
          "type": "integer"
        },
        "generated_view_count": {
          "type": "integer"
        },
        "real_coverage_score": {
          "type": "number",
          "description": "Real Coverage Score, 0..1 over the view sphere."
        },
        "expected_reconstruction_confidence": {
          "type": "number",
          "description": "0..1; capped at 0.5 for a single picture."
        },
        "symmetry_axis": {
          "type": "string"
        },
        "is_hypothesis": {
          "type": "boolean",
          "description": "True when only one real picture was available."
        },
        "missing_views": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "understanding": {
          "type": "object",
          "description": "Models and device actually used, measured peak VRAM."
        }
      },
      "required": [
        "report_file",
        "preview_file",
        "real_coverage_score",
        "expected_reconstruction_confidence"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 8589934592,
      "vramBytes": {
        "auto": 4294967296
      }
    },
    "supportedBackends": [
      "proxyfit"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_MeshConstruct",
      "operation": "analyze_views",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "views_generate",
    "name": "Generate new views",
    "description": "Generate the requested viewpoints of the object locally. Real photographs are reused when they already cover a requested angle.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "images": {
          "type": "array",
          "title": "Input images",
          "items": {
            "type": "object",
            "title": "Input image",
            "additionalProperties": false,
            "required": [
              "file"
            ],
            "properties": {
              "file": {
                "type": "string",
                "title": "Image file",
                "x-cy-kind": "Image",
                "minLength": 1,
                "maxLength": 1024,
                "description": "Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
              },
              "name": {
                "type": "string",
                "title": "Name",
                "maxLength": 120,
                "default": "",
                "description": "Identifier used in the View Set; the file stem is used when it is empty."
              },
              "view": {
                "type": "string",
                "title": "Declared viewpoint",
                "enum": [
                  "Auto",
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Rear",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "default": "Auto",
                "x-cy-kind": "Enum",
                "description": "Declaring the viewpoint is exact and is the recommended input. Auto runs the automatic estimator, which only measures an azimuth for narrow baselines and reports its confidence."
              },
              "azimuth": {
                "type": "number",
                "title": "Azimuth",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "elevation": {
                "type": "number",
                "title": "Elevation",
                "minimum": -90,
                "maximum": 90,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "roll": {
                "type": "number",
                "title": "Roll",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "fov": {
                "type": "number",
                "title": "Horizontal field of view",
                "minimum": 1,
                "maximum": 179,
                "description": "Horizontal field of view in degrees, when it is known."
              }
            }
          },
          "minItems": 1,
          "maxItems": 24,
          "default": [],
          "x-cy-kind": "Array",
          "description": "One or more images of the same object. Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
        },
        "segmentation_backend": {
          "type": "string",
          "title": "Segmentation backend",
          "enum": [
            "sam2",
            "classical",
            "alpha"
          ],
          "default": "sam2",
          "x-cy-kind": "Enum",
          "description": "sam2 uses the local SAM 2.1 weights. classical is a GrabCut fallback that needs no model. alpha uses the alpha channel of the supplied image."
        },
        "device": {
          "type": "string",
          "title": "Compute device",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "Auto selects CUDA when a device is present. CPU works for segmentation and analysis; generation on CPU is extremely slow and is not validated."
        },
        "force_same_object": {
          "type": "boolean",
          "title": "Use the images even when they may show different objects",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Same-object verification reports suspicious images and refuses to generate from them. Enable this to proceed anyway."
        },
        "keep_input_copies": {
          "type": "boolean",
          "title": "Keep the private input copies after processing",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Private input copies are deleted when the worker stops, including on failure and cancellation. Original files and generated results are never deleted.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "background": {
          "type": "string",
          "title": "Background",
          "enum": [
            "transparent",
            "neutral",
            "original"
          ],
          "default": "transparent",
          "x-cy-kind": "Enum",
          "description": "transparent writes RGBA using the object mask. neutral composites on a flat grey. original keeps the background the backend produced."
        },
        "resolution": {
          "type": "integer",
          "title": "Output resolution",
          "enum": [
            0,
            320,
            512,
            768,
            1024
          ],
          "default": 0,
          "x-cy-kind": "Enum",
          "description": "0 keeps the native resolution of the backend. A larger value only applies when resampling is enabled; resampling adds no detail."
        },
        "upscale": {
          "type": "boolean",
          "title": "Allow resampling above the native resolution",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Lanczos resampling only. This Tool performs no super resolution."
        },
        "symmetry": {
          "type": "string",
          "title": "Symmetry",
          "enum": [
            "auto",
            "off",
            "force"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "auto mirrors an existing view only when the measured silhouette symmetry passes the threshold. force mirrors regardless and marks the result. off never mirrors."
        },
        "symmetry_threshold": {
          "type": "number",
          "title": "Symmetry threshold",
          "minimum": 0.0,
          "maximum": 1.0,
          "default": 0.82,
          "description": "Minimum silhouette symmetry score accepted for an automatic mirror.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "allow_mirror": {
          "type": "boolean",
          "title": "Allow mirrored views",
          "default": true,
          "x-cy-kind": "Boolean",
          "description": "Mirroring an existing view is instant and uses no model, but it assumes bilateral symmetry."
        },
        "prefer_real": {
          "type": "boolean",
          "title": "Never replace a real view by a generated one",
          "default": true,
          "x-cy-kind": "Boolean",
          "description": "When a real photograph already covers a requested viewpoint it is reused instead of generated."
        },
        "reuse_tolerance": {
          "type": "number",
          "title": "Reuse tolerance",
          "minimum": 0.0,
          "maximum": 90.0,
          "default": 15.0,
          "description": "Angular distance in degrees within which a real photograph answers a requested viewpoint.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "seed": {
          "type": "integer",
          "title": "Seed",
          "minimum": -1,
          "maximum": 2147483647,
          "default": -1,
          "description": "-1 draws a seed. The resolved seed is reported in the outputs and in the View Set so a run can be repeated.",
          "x-cy-kind": "Seed"
        },
        "steps": {
          "type": "integer",
          "title": "Diffusion steps",
          "minimum": 4,
          "maximum": 200,
          "default": 36,
          "description": "Only used by backends that expose a step count."
        },
        "guidance": {
          "type": "number",
          "title": "Guidance scale",
          "minimum": 0.5,
          "maximum": 20.0,
          "default": 4.0,
          "description": "Classifier-free guidance of the generation backend."
        },
        "variants": {
          "type": "integer",
          "title": "Variants per view",
          "minimum": 1,
          "maximum": 8,
          "default": 1,
          "description": "Each variant is a complete generation with its own seed, so the best one can be selected afterwards."
        },
        "generate_normals": {
          "type": "boolean",
          "title": "Also generate view-space normal maps",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Uses the Zero123++ normal ControlNet. It also produces a matted alpha channel that is more accurate than the segmentation backend."
        },
        "normal_guidance": {
          "type": "number",
          "title": "Normal guidance scale",
          "minimum": 0.5,
          "maximum": 20.0,
          "default": 4.0,
          "description": "Guidance used for the normal pass only.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "condition_ratio": {
          "type": "number",
          "title": "Object fill ratio of the conditioning image",
          "minimum": 0.5,
          "maximum": 1.0,
          "default": 0.95,
          "description": "Fraction of the square conditioning image the object occupies before generation.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "targets": {
          "type": "array",
          "title": "Requested views",
          "items": {
            "type": "object",
            "title": "Requested view",
            "additionalProperties": false,
            "required": [],
            "properties": {
              "view": {
                "type": "string",
                "title": "Preset",
                "enum": [
                  "Custom",
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Rear",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "default": "Custom",
                "x-cy-kind": "Enum",
                "description": "A preset viewpoint, or Custom to use the angles below."
              },
              "azimuth": {
                "type": "number",
                "title": "Azimuth",
                "minimum": -180,
                "maximum": 180,
                "default": 0.0,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "elevation": {
                "type": "number",
                "title": "Elevation",
                "minimum": -90,
                "maximum": 90,
                "default": 0.0,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "roll": {
                "type": "number",
                "title": "Roll",
                "minimum": -180,
                "maximum": 180,
                "default": 0.0,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "name": {
                "type": "string",
                "title": "Name",
                "maxLength": 120,
                "default": "",
                "description": "Name of the produced view; a preset name is used when empty."
              }
            }
          },
          "minItems": 1,
          "maxItems": 48,
          "default": [],
          "x-cy-kind": "Array",
          "description": "Preset viewpoints, arbitrary azimuth/elevation/roll, or a mix. A requested view already covered by a real photograph is reused instead of generated."
        }
      },
      "required": [
        "images",
        "targets"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "viewSet",
        "directory",
        "thumbnail",
        "views",
        "coverage",
        "sameObjectConfidence",
        "recommendations",
        "generatedCount",
        "realCount",
        "lowConfidenceViews",
        "seeds",
        "device",
        "peakVramGiB",
        "seconds",
        "notes"
      ],
      "properties": {
        "viewSet": {
          "type": "string"
        },
        "directory": {
          "type": "string"
        },
        "thumbnail": {
          "type": "string"
        },
        "views": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true,
            "required": [
              "name",
              "viewType",
              "azimuth",
              "elevation",
              "roll",
              "isReal",
              "isGenerated",
              "image",
              "confidence"
            ],
            "properties": {
              "name": {
                "type": "string"
              },
              "viewType": {
                "type": "string"
              },
              "azimuth": {
                "type": "number"
              },
              "elevation": {
                "type": "number"
              },
              "roll": {
                "type": "number"
              },
              "fov": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "isReal": {
                "type": "boolean"
              },
              "isGenerated": {
                "type": "boolean"
              },
              "image": {
                "type": "string"
              },
              "mask": {
                "type": "string"
              },
              "normal": {
                "type": "string"
              },
              "confidence": {
                "type": "number"
              },
              "sourceViews": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              },
              "generationBackend": {
                "type": "string"
              },
              "modelVersion": {
                "type": "string"
              },
              "method": {
                "type": "string"
              },
              "targetAzimuth": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "targetElevation": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "targetRoll": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "poseError": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "notes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          }
        },
        "coverage": {
          "type": "object",
          "additionalProperties": true
        },
        "sameObjectConfidence": {
          "type": "number"
        },
        "recommendations": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "requestedViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "generatedCount": {
          "type": "integer"
        },
        "realCount": {
          "type": "integer"
        },
        "lowConfidenceViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "seeds": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "symmetryScore": {
          "type": "number"
        },
        "device": {
          "type": "string"
        },
        "peakVramGiB": {
          "type": "number"
        },
        "seconds": {
          "type": "number"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      }
    },
    "resourceRequirements": {
      "ramBytes": 12884901888,
      "vramBytes": {
        "auto": 8589934592
      },
      "diskBytes": 1073741824
    },
    "supportedBackends": [
      "zero123plus",
      "mirror"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_ViewGenerator",
      "operation": "generate_views",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "views_auto_complete",
    "name": "Complete a view set",
    "description": "Analyse the supplied images, decide which important viewpoints are missing and generate only those.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "images": {
          "type": "array",
          "title": "Input images",
          "items": {
            "type": "object",
            "title": "Input image",
            "additionalProperties": false,
            "required": [
              "file"
            ],
            "properties": {
              "file": {
                "type": "string",
                "title": "Image file",
                "x-cy-kind": "Image",
                "minLength": 1,
                "maxLength": 1024,
                "description": "Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
              },
              "name": {
                "type": "string",
                "title": "Name",
                "maxLength": 120,
                "default": "",
                "description": "Identifier used in the View Set; the file stem is used when it is empty."
              },
              "view": {
                "type": "string",
                "title": "Declared viewpoint",
                "enum": [
                  "Auto",
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Rear",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "default": "Auto",
                "x-cy-kind": "Enum",
                "description": "Declaring the viewpoint is exact and is the recommended input. Auto runs the automatic estimator, which only measures an azimuth for narrow baselines and reports its confidence."
              },
              "azimuth": {
                "type": "number",
                "title": "Azimuth",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "elevation": {
                "type": "number",
                "title": "Elevation",
                "minimum": -90,
                "maximum": 90,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "roll": {
                "type": "number",
                "title": "Roll",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "fov": {
                "type": "number",
                "title": "Horizontal field of view",
                "minimum": 1,
                "maximum": 179,
                "description": "Horizontal field of view in degrees, when it is known."
              }
            }
          },
          "minItems": 1,
          "maxItems": 24,
          "default": [],
          "x-cy-kind": "Array",
          "description": "One or more images of the same object. Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
        },
        "segmentation_backend": {
          "type": "string",
          "title": "Segmentation backend",
          "enum": [
            "sam2",
            "classical",
            "alpha"
          ],
          "default": "sam2",
          "x-cy-kind": "Enum",
          "description": "sam2 uses the local SAM 2.1 weights. classical is a GrabCut fallback that needs no model. alpha uses the alpha channel of the supplied image."
        },
        "device": {
          "type": "string",
          "title": "Compute device",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "Auto selects CUDA when a device is present. CPU works for segmentation and analysis; generation on CPU is extremely slow and is not validated."
        },
        "force_same_object": {
          "type": "boolean",
          "title": "Use the images even when they may show different objects",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Same-object verification reports suspicious images and refuses to generate from them. Enable this to proceed anyway."
        },
        "keep_input_copies": {
          "type": "boolean",
          "title": "Keep the private input copies after processing",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Private input copies are deleted when the worker stops, including on failure and cancellation. Original files and generated results are never deleted.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "background": {
          "type": "string",
          "title": "Background",
          "enum": [
            "transparent",
            "neutral",
            "original"
          ],
          "default": "transparent",
          "x-cy-kind": "Enum",
          "description": "transparent writes RGBA using the object mask. neutral composites on a flat grey. original keeps the background the backend produced."
        },
        "resolution": {
          "type": "integer",
          "title": "Output resolution",
          "enum": [
            0,
            320,
            512,
            768,
            1024
          ],
          "default": 0,
          "x-cy-kind": "Enum",
          "description": "0 keeps the native resolution of the backend. A larger value only applies when resampling is enabled; resampling adds no detail."
        },
        "upscale": {
          "type": "boolean",
          "title": "Allow resampling above the native resolution",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Lanczos resampling only. This Tool performs no super resolution."
        },
        "symmetry": {
          "type": "string",
          "title": "Symmetry",
          "enum": [
            "auto",
            "off",
            "force"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "auto mirrors an existing view only when the measured silhouette symmetry passes the threshold. force mirrors regardless and marks the result. off never mirrors."
        },
        "symmetry_threshold": {
          "type": "number",
          "title": "Symmetry threshold",
          "minimum": 0.0,
          "maximum": 1.0,
          "default": 0.82,
          "description": "Minimum silhouette symmetry score accepted for an automatic mirror.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "allow_mirror": {
          "type": "boolean",
          "title": "Allow mirrored views",
          "default": true,
          "x-cy-kind": "Boolean",
          "description": "Mirroring an existing view is instant and uses no model, but it assumes bilateral symmetry."
        },
        "prefer_real": {
          "type": "boolean",
          "title": "Never replace a real view by a generated one",
          "default": true,
          "x-cy-kind": "Boolean",
          "description": "When a real photograph already covers a requested viewpoint it is reused instead of generated."
        },
        "reuse_tolerance": {
          "type": "number",
          "title": "Reuse tolerance",
          "minimum": 0.0,
          "maximum": 90.0,
          "default": 15.0,
          "description": "Angular distance in degrees within which a real photograph answers a requested viewpoint.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "seed": {
          "type": "integer",
          "title": "Seed",
          "minimum": -1,
          "maximum": 2147483647,
          "default": -1,
          "description": "-1 draws a seed. The resolved seed is reported in the outputs and in the View Set so a run can be repeated.",
          "x-cy-kind": "Seed"
        },
        "steps": {
          "type": "integer",
          "title": "Diffusion steps",
          "minimum": 4,
          "maximum": 200,
          "default": 36,
          "description": "Only used by backends that expose a step count."
        },
        "guidance": {
          "type": "number",
          "title": "Guidance scale",
          "minimum": 0.5,
          "maximum": 20.0,
          "default": 4.0,
          "description": "Classifier-free guidance of the generation backend."
        },
        "variants": {
          "type": "integer",
          "title": "Variants per view",
          "minimum": 1,
          "maximum": 8,
          "default": 1,
          "description": "Each variant is a complete generation with its own seed, so the best one can be selected afterwards."
        },
        "generate_normals": {
          "type": "boolean",
          "title": "Also generate view-space normal maps",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Uses the Zero123++ normal ControlNet. It also produces a matted alpha channel that is more accurate than the segmentation backend."
        },
        "normal_guidance": {
          "type": "number",
          "title": "Normal guidance scale",
          "minimum": 0.5,
          "maximum": 20.0,
          "default": 4.0,
          "description": "Guidance used for the normal pass only.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "condition_ratio": {
          "type": "number",
          "title": "Object fill ratio of the conditioning image",
          "minimum": 0.5,
          "maximum": 1.0,
          "default": 0.95,
          "description": "Fraction of the square conditioning image the object occupies before generation.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "include_polar": {
          "type": "boolean",
          "title": "Include Top and Bottom",
          "default": true,
          "x-cy-kind": "Boolean"
        },
        "max_views": {
          "type": "integer",
          "title": "Maximum generated views",
          "minimum": 1,
          "maximum": 16,
          "default": 8
        }
      },
      "required": [
        "images"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "viewSet",
        "directory",
        "thumbnail",
        "views",
        "coverage",
        "sameObjectConfidence",
        "recommendations",
        "generatedCount",
        "realCount",
        "lowConfidenceViews",
        "seeds",
        "device",
        "peakVramGiB",
        "seconds",
        "notes"
      ],
      "properties": {
        "viewSet": {
          "type": "string"
        },
        "directory": {
          "type": "string"
        },
        "thumbnail": {
          "type": "string"
        },
        "views": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true,
            "required": [
              "name",
              "viewType",
              "azimuth",
              "elevation",
              "roll",
              "isReal",
              "isGenerated",
              "image",
              "confidence"
            ],
            "properties": {
              "name": {
                "type": "string"
              },
              "viewType": {
                "type": "string"
              },
              "azimuth": {
                "type": "number"
              },
              "elevation": {
                "type": "number"
              },
              "roll": {
                "type": "number"
              },
              "fov": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "isReal": {
                "type": "boolean"
              },
              "isGenerated": {
                "type": "boolean"
              },
              "image": {
                "type": "string"
              },
              "mask": {
                "type": "string"
              },
              "normal": {
                "type": "string"
              },
              "confidence": {
                "type": "number"
              },
              "sourceViews": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              },
              "generationBackend": {
                "type": "string"
              },
              "modelVersion": {
                "type": "string"
              },
              "method": {
                "type": "string"
              },
              "targetAzimuth": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "targetElevation": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "targetRoll": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "poseError": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "notes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          }
        },
        "coverage": {
          "type": "object",
          "additionalProperties": true
        },
        "sameObjectConfidence": {
          "type": "number"
        },
        "recommendations": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "requestedViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "generatedCount": {
          "type": "integer"
        },
        "realCount": {
          "type": "integer"
        },
        "lowConfidenceViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "seeds": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "symmetryScore": {
          "type": "number"
        },
        "device": {
          "type": "string"
        },
        "peakVramGiB": {
          "type": "number"
        },
        "seconds": {
          "type": "number"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      }
    },
    "resourceRequirements": {
      "ramBytes": 12884901888,
      "vramBytes": {
        "auto": 8589934592
      }
    },
    "supportedBackends": [
      "zero123plus",
      "mirror"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_ViewGenerator",
      "operation": "auto_complete_view_set",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "views_turntable",
    "name": "Turntable views",
    "description": "Produce N equally spaced views around the object, on one ring or on several rings at different elevations.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "images": {
          "type": "array",
          "title": "Input images",
          "items": {
            "type": "object",
            "title": "Input image",
            "additionalProperties": false,
            "required": [
              "file"
            ],
            "properties": {
              "file": {
                "type": "string",
                "title": "Image file",
                "x-cy-kind": "Image",
                "minLength": 1,
                "maxLength": 1024,
                "description": "Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
              },
              "name": {
                "type": "string",
                "title": "Name",
                "maxLength": 120,
                "default": "",
                "description": "Identifier used in the View Set; the file stem is used when it is empty."
              },
              "view": {
                "type": "string",
                "title": "Declared viewpoint",
                "enum": [
                  "Auto",
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Rear",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "default": "Auto",
                "x-cy-kind": "Enum",
                "description": "Declaring the viewpoint is exact and is the recommended input. Auto runs the automatic estimator, which only measures an azimuth for narrow baselines and reports its confidence."
              },
              "azimuth": {
                "type": "number",
                "title": "Azimuth",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "elevation": {
                "type": "number",
                "title": "Elevation",
                "minimum": -90,
                "maximum": 90,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "roll": {
                "type": "number",
                "title": "Roll",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "fov": {
                "type": "number",
                "title": "Horizontal field of view",
                "minimum": 1,
                "maximum": 179,
                "description": "Horizontal field of view in degrees, when it is known."
              }
            }
          },
          "minItems": 1,
          "maxItems": 24,
          "default": [],
          "x-cy-kind": "Array",
          "description": "One or more images of the same object. Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
        },
        "segmentation_backend": {
          "type": "string",
          "title": "Segmentation backend",
          "enum": [
            "sam2",
            "classical",
            "alpha"
          ],
          "default": "sam2",
          "x-cy-kind": "Enum",
          "description": "sam2 uses the local SAM 2.1 weights. classical is a GrabCut fallback that needs no model. alpha uses the alpha channel of the supplied image."
        },
        "device": {
          "type": "string",
          "title": "Compute device",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "Auto selects CUDA when a device is present. CPU works for segmentation and analysis; generation on CPU is extremely slow and is not validated."
        },
        "force_same_object": {
          "type": "boolean",
          "title": "Use the images even when they may show different objects",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Same-object verification reports suspicious images and refuses to generate from them. Enable this to proceed anyway."
        },
        "keep_input_copies": {
          "type": "boolean",
          "title": "Keep the private input copies after processing",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Private input copies are deleted when the worker stops, including on failure and cancellation. Original files and generated results are never deleted.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "background": {
          "type": "string",
          "title": "Background",
          "enum": [
            "transparent",
            "neutral",
            "original"
          ],
          "default": "transparent",
          "x-cy-kind": "Enum",
          "description": "transparent writes RGBA using the object mask. neutral composites on a flat grey. original keeps the background the backend produced."
        },
        "resolution": {
          "type": "integer",
          "title": "Output resolution",
          "enum": [
            0,
            320,
            512,
            768,
            1024
          ],
          "default": 0,
          "x-cy-kind": "Enum",
          "description": "0 keeps the native resolution of the backend. A larger value only applies when resampling is enabled; resampling adds no detail."
        },
        "upscale": {
          "type": "boolean",
          "title": "Allow resampling above the native resolution",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Lanczos resampling only. This Tool performs no super resolution."
        },
        "symmetry": {
          "type": "string",
          "title": "Symmetry",
          "enum": [
            "auto",
            "off",
            "force"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "auto mirrors an existing view only when the measured silhouette symmetry passes the threshold. force mirrors regardless and marks the result. off never mirrors."
        },
        "symmetry_threshold": {
          "type": "number",
          "title": "Symmetry threshold",
          "minimum": 0.0,
          "maximum": 1.0,
          "default": 0.82,
          "description": "Minimum silhouette symmetry score accepted for an automatic mirror.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "allow_mirror": {
          "type": "boolean",
          "title": "Allow mirrored views",
          "default": true,
          "x-cy-kind": "Boolean",
          "description": "Mirroring an existing view is instant and uses no model, but it assumes bilateral symmetry."
        },
        "prefer_real": {
          "type": "boolean",
          "title": "Never replace a real view by a generated one",
          "default": true,
          "x-cy-kind": "Boolean",
          "description": "When a real photograph already covers a requested viewpoint it is reused instead of generated."
        },
        "reuse_tolerance": {
          "type": "number",
          "title": "Reuse tolerance",
          "minimum": 0.0,
          "maximum": 90.0,
          "default": 15.0,
          "description": "Angular distance in degrees within which a real photograph answers a requested viewpoint.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "seed": {
          "type": "integer",
          "title": "Seed",
          "minimum": -1,
          "maximum": 2147483647,
          "default": -1,
          "description": "-1 draws a seed. The resolved seed is reported in the outputs and in the View Set so a run can be repeated.",
          "x-cy-kind": "Seed"
        },
        "steps": {
          "type": "integer",
          "title": "Diffusion steps",
          "minimum": 4,
          "maximum": 200,
          "default": 36,
          "description": "Only used by backends that expose a step count."
        },
        "guidance": {
          "type": "number",
          "title": "Guidance scale",
          "minimum": 0.5,
          "maximum": 20.0,
          "default": 4.0,
          "description": "Classifier-free guidance of the generation backend."
        },
        "variants": {
          "type": "integer",
          "title": "Variants per view",
          "minimum": 1,
          "maximum": 8,
          "default": 1,
          "description": "Each variant is a complete generation with its own seed, so the best one can be selected afterwards."
        },
        "generate_normals": {
          "type": "boolean",
          "title": "Also generate view-space normal maps",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Uses the Zero123++ normal ControlNet. It also produces a matted alpha channel that is more accurate than the segmentation backend."
        },
        "normal_guidance": {
          "type": "number",
          "title": "Normal guidance scale",
          "minimum": 0.5,
          "maximum": 20.0,
          "default": 4.0,
          "description": "Guidance used for the normal pass only.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "condition_ratio": {
          "type": "number",
          "title": "Object fill ratio of the conditioning image",
          "minimum": 0.5,
          "maximum": 1.0,
          "default": 0.95,
          "description": "Fraction of the square conditioning image the object occupies before generation.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "count": {
          "type": "integer",
          "title": "Views per ring",
          "minimum": 2,
          "maximum": 36,
          "default": 8,
          "description": "Number of equally spaced azimuths on each ring."
        },
        "elevation": {
          "type": "number",
          "title": "Ring elevation",
          "minimum": -90,
          "maximum": 90,
          "default": 0.0,
          "description": "Used when no explicit list of ring elevations is given."
        },
        "start_azimuth": {
          "type": "number",
          "title": "First azimuth",
          "minimum": -180,
          "maximum": 180,
          "default": 0.0
        },
        "ring_elevations": {
          "type": "array",
          "title": "Ring elevations",
          "items": {
            "type": "number",
            "minimum": -90,
            "maximum": 90
          },
          "maxItems": 6,
          "x-cy-kind": "Array",
          "description": "One ring per elevation, for example [0, 30, -20]. Overrides the single ring elevation when present."
        }
      },
      "required": [
        "images"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "viewSet",
        "directory",
        "thumbnail",
        "views",
        "coverage",
        "sameObjectConfidence",
        "recommendations",
        "generatedCount",
        "realCount",
        "lowConfidenceViews",
        "seeds",
        "device",
        "peakVramGiB",
        "seconds",
        "notes"
      ],
      "properties": {
        "viewSet": {
          "type": "string"
        },
        "directory": {
          "type": "string"
        },
        "thumbnail": {
          "type": "string"
        },
        "views": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true,
            "required": [
              "name",
              "viewType",
              "azimuth",
              "elevation",
              "roll",
              "isReal",
              "isGenerated",
              "image",
              "confidence"
            ],
            "properties": {
              "name": {
                "type": "string"
              },
              "viewType": {
                "type": "string"
              },
              "azimuth": {
                "type": "number"
              },
              "elevation": {
                "type": "number"
              },
              "roll": {
                "type": "number"
              },
              "fov": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "isReal": {
                "type": "boolean"
              },
              "isGenerated": {
                "type": "boolean"
              },
              "image": {
                "type": "string"
              },
              "mask": {
                "type": "string"
              },
              "normal": {
                "type": "string"
              },
              "confidence": {
                "type": "number"
              },
              "sourceViews": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              },
              "generationBackend": {
                "type": "string"
              },
              "modelVersion": {
                "type": "string"
              },
              "method": {
                "type": "string"
              },
              "targetAzimuth": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "targetElevation": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "targetRoll": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "poseError": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "notes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          }
        },
        "coverage": {
          "type": "object",
          "additionalProperties": true
        },
        "sameObjectConfidence": {
          "type": "number"
        },
        "recommendations": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "requestedViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "generatedCount": {
          "type": "integer"
        },
        "realCount": {
          "type": "integer"
        },
        "lowConfidenceViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "seeds": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "symmetryScore": {
          "type": "number"
        },
        "device": {
          "type": "string"
        },
        "peakVramGiB": {
          "type": "number"
        },
        "seconds": {
          "type": "number"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      }
    },
    "resourceRequirements": {
      "ramBytes": 12884901888,
      "vramBytes": {
        "auto": 8589934592
      }
    },
    "supportedBackends": [
      "zero123plus"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_ViewGenerator",
      "operation": "turntable_views",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "views_mirror",
    "name": "Mirror a view",
    "description": "Produce the opposite view by mirroring one real image. A geometric flip, not a generation: it is only valid for a symmetric object.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "images": {
          "type": "array",
          "title": "Image to mirror",
          "items": {
            "type": "object",
            "title": "Input image",
            "additionalProperties": false,
            "required": [
              "file"
            ],
            "properties": {
              "file": {
                "type": "string",
                "title": "Image file",
                "x-cy-kind": "Image",
                "minLength": 1,
                "maxLength": 1024,
                "description": "Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
              },
              "name": {
                "type": "string",
                "title": "Name",
                "maxLength": 120,
                "default": "",
                "description": "Identifier used in the View Set; the file stem is used when it is empty."
              },
              "view": {
                "type": "string",
                "title": "Declared viewpoint",
                "enum": [
                  "Auto",
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Rear",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "default": "Auto",
                "x-cy-kind": "Enum",
                "description": "Declaring the viewpoint is exact and is the recommended input. Auto runs the automatic estimator, which only measures an azimuth for narrow baselines and reports its confidence."
              },
              "azimuth": {
                "type": "number",
                "title": "Azimuth",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "elevation": {
                "type": "number",
                "title": "Elevation",
                "minimum": -90,
                "maximum": 90,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "roll": {
                "type": "number",
                "title": "Roll",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "fov": {
                "type": "number",
                "title": "Horizontal field of view",
                "minimum": 1,
                "maximum": 179,
                "description": "Horizontal field of view in degrees, when it is known."
              }
            }
          },
          "minItems": 1,
          "maxItems": 1,
          "default": [],
          "x-cy-kind": "Array",
          "description": "One or more images of the same object. Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
        },
        "segmentation_backend": {
          "type": "string",
          "title": "Segmentation backend",
          "enum": [
            "sam2",
            "classical",
            "alpha"
          ],
          "default": "sam2",
          "x-cy-kind": "Enum",
          "description": "sam2 uses the local SAM 2.1 weights. classical is a GrabCut fallback that needs no model. alpha uses the alpha channel of the supplied image."
        },
        "device": {
          "type": "string",
          "title": "Compute device",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "Auto selects CUDA when a device is present. CPU works for segmentation and analysis; generation on CPU is extremely slow and is not validated."
        },
        "force_same_object": {
          "type": "boolean",
          "title": "Use the images even when they may show different objects",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Same-object verification reports suspicious images and refuses to generate from them. Enable this to proceed anyway."
        },
        "keep_input_copies": {
          "type": "boolean",
          "title": "Keep the private input copies after processing",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Private input copies are deleted when the worker stops, including on failure and cancellation. Original files and generated results are never deleted.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "background": {
          "type": "string",
          "title": "Background",
          "enum": [
            "transparent",
            "neutral",
            "original"
          ],
          "default": "transparent",
          "x-cy-kind": "Enum",
          "description": "transparent writes RGBA using the object mask. neutral composites on a flat grey. original keeps the background the backend produced."
        },
        "resolution": {
          "type": "integer",
          "title": "Output resolution",
          "enum": [
            0,
            320,
            512,
            768,
            1024
          ],
          "default": 0,
          "x-cy-kind": "Enum",
          "description": "0 keeps the native resolution of the backend. A larger value only applies when resampling is enabled; resampling adds no detail."
        },
        "upscale": {
          "type": "boolean",
          "title": "Allow resampling above the native resolution",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Lanczos resampling only. This Tool performs no super resolution."
        },
        "symmetry": {
          "type": "string",
          "title": "Symmetry",
          "enum": [
            "auto",
            "off",
            "force"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "auto mirrors an existing view only when the measured silhouette symmetry passes the threshold. force mirrors regardless and marks the result. off never mirrors."
        },
        "symmetry_threshold": {
          "type": "number",
          "title": "Symmetry threshold",
          "minimum": 0.0,
          "maximum": 1.0,
          "default": 0.82,
          "description": "Minimum silhouette symmetry score accepted for an automatic mirror.",
          "x-cy-ui": {
            "advanced": true
          }
        }
      },
      "required": [
        "images"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "viewSet",
        "directory",
        "thumbnail",
        "views",
        "coverage",
        "sameObjectConfidence",
        "recommendations",
        "generatedCount",
        "realCount",
        "lowConfidenceViews",
        "seeds",
        "device",
        "peakVramGiB",
        "seconds",
        "notes"
      ],
      "properties": {
        "viewSet": {
          "type": "string"
        },
        "directory": {
          "type": "string"
        },
        "thumbnail": {
          "type": "string"
        },
        "views": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true,
            "required": [
              "name",
              "viewType",
              "azimuth",
              "elevation",
              "roll",
              "isReal",
              "isGenerated",
              "image",
              "confidence"
            ],
            "properties": {
              "name": {
                "type": "string"
              },
              "viewType": {
                "type": "string"
              },
              "azimuth": {
                "type": "number"
              },
              "elevation": {
                "type": "number"
              },
              "roll": {
                "type": "number"
              },
              "fov": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "isReal": {
                "type": "boolean"
              },
              "isGenerated": {
                "type": "boolean"
              },
              "image": {
                "type": "string"
              },
              "mask": {
                "type": "string"
              },
              "normal": {
                "type": "string"
              },
              "confidence": {
                "type": "number"
              },
              "sourceViews": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              },
              "generationBackend": {
                "type": "string"
              },
              "modelVersion": {
                "type": "string"
              },
              "method": {
                "type": "string"
              },
              "targetAzimuth": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "targetElevation": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "targetRoll": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "poseError": {
                "type": [
                  "number",
                  "null"
                ]
              },
              "notes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          }
        },
        "coverage": {
          "type": "object",
          "additionalProperties": true
        },
        "sameObjectConfidence": {
          "type": "number"
        },
        "recommendations": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "requestedViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "generatedCount": {
          "type": "integer"
        },
        "realCount": {
          "type": "integer"
        },
        "lowConfidenceViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "seeds": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "symmetryScore": {
          "type": "number"
        },
        "device": {
          "type": "string"
        },
        "peakVramGiB": {
          "type": "number"
        },
        "seconds": {
          "type": "number"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      }
    },
    "resourceRequirements": {
      "ramBytes": 2147483648
    },
    "supportedBackends": [
      "mirror"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_ViewGenerator",
      "operation": "mirror_view",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "views_validate",
    "name": "Score candidate views",
    "description": "Score candidate views against the real photographs of the same object: identity, features, colour and materials.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "images": {
          "type": "array",
          "title": "Input images",
          "items": {
            "type": "object",
            "title": "Input image",
            "additionalProperties": false,
            "required": [
              "file"
            ],
            "properties": {
              "file": {
                "type": "string",
                "title": "Image file",
                "x-cy-kind": "Image",
                "minLength": 1,
                "maxLength": 1024,
                "description": "Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
              },
              "name": {
                "type": "string",
                "title": "Name",
                "maxLength": 120,
                "default": "",
                "description": "Identifier used in the View Set; the file stem is used when it is empty."
              },
              "view": {
                "type": "string",
                "title": "Declared viewpoint",
                "enum": [
                  "Auto",
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Rear",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "default": "Auto",
                "x-cy-kind": "Enum",
                "description": "Declaring the viewpoint is exact and is the recommended input. Auto runs the automatic estimator, which only measures an azimuth for narrow baselines and reports its confidence."
              },
              "azimuth": {
                "type": "number",
                "title": "Azimuth",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "elevation": {
                "type": "number",
                "title": "Elevation",
                "minimum": -90,
                "maximum": 90,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "roll": {
                "type": "number",
                "title": "Roll",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "fov": {
                "type": "number",
                "title": "Horizontal field of view",
                "minimum": 1,
                "maximum": 179,
                "description": "Horizontal field of view in degrees, when it is known."
              }
            }
          },
          "minItems": 1,
          "maxItems": 24,
          "default": [],
          "x-cy-kind": "Array",
          "description": "One or more images of the same object. Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
        },
        "segmentation_backend": {
          "type": "string",
          "title": "Segmentation backend",
          "enum": [
            "sam2",
            "classical",
            "alpha"
          ],
          "default": "sam2",
          "x-cy-kind": "Enum",
          "description": "sam2 uses the local SAM 2.1 weights. classical is a GrabCut fallback that needs no model. alpha uses the alpha channel of the supplied image."
        },
        "device": {
          "type": "string",
          "title": "Compute device",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "Auto selects CUDA when a device is present. CPU works for segmentation and analysis; generation on CPU is extremely slow and is not validated."
        },
        "force_same_object": {
          "type": "boolean",
          "title": "Use the images even when they may show different objects",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Same-object verification reports suspicious images and refuses to generate from them. Enable this to proceed anyway."
        },
        "keep_input_copies": {
          "type": "boolean",
          "title": "Keep the private input copies after processing",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Private input copies are deleted when the worker stops, including on failure and cancellation. Original files and generated results are never deleted.",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "candidates": {
          "type": "array",
          "title": "Views to validate",
          "items": {
            "type": "object",
            "title": "Input image",
            "additionalProperties": false,
            "required": [
              "file"
            ],
            "properties": {
              "file": {
                "type": "string",
                "title": "Image file",
                "x-cy-kind": "Image",
                "minLength": 1,
                "maxLength": 1024,
                "description": "Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
              },
              "name": {
                "type": "string",
                "title": "Name",
                "maxLength": 120,
                "default": "",
                "description": "Identifier used in the View Set; the file stem is used when it is empty."
              },
              "view": {
                "type": "string",
                "title": "Declared viewpoint",
                "enum": [
                  "Auto",
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Rear",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "default": "Auto",
                "x-cy-kind": "Enum",
                "description": "Declaring the viewpoint is exact and is the recommended input. Auto runs the automatic estimator, which only measures an azimuth for narrow baselines and reports its confidence."
              },
              "azimuth": {
                "type": "number",
                "title": "Azimuth",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "elevation": {
                "type": "number",
                "title": "Elevation",
                "minimum": -90,
                "maximum": 90,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "roll": {
                "type": "number",
                "title": "Roll",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "fov": {
                "type": "number",
                "title": "Horizontal field of view",
                "minimum": 1,
                "maximum": 179,
                "description": "Horizontal field of view in degrees, when it is known."
              }
            }
          },
          "minItems": 1,
          "maxItems": 24,
          "default": [],
          "x-cy-kind": "Array",
          "description": "One or more images of the same object. Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
        }
      },
      "required": [
        "images",
        "candidates"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "candidates",
        "referenceCount",
        "device",
        "deviceNote",
        "directory",
        "lowConfidenceViews",
        "seconds"
      ],
      "properties": {
        "candidates": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true,
            "required": [
              "name",
              "file",
              "state",
              "confidence",
              "signals"
            ],
            "properties": {
              "name": {
                "type": "string"
              },
              "file": {
                "type": "string"
              },
              "state": {
                "type": "string"
              },
              "confidence": {
                "type": "number"
              },
              "signals": {
                "type": "object",
                "additionalProperties": true
              },
              "weights": {
                "type": "object",
                "additionalProperties": true
              },
              "width": {
                "type": "integer"
              },
              "height": {
                "type": "integer"
              },
              "notes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          }
        },
        "referenceCount": {
          "type": "integer"
        },
        "device": {
          "type": "string"
        },
        "deviceNote": {
          "type": "string"
        },
        "directory": {
          "type": "string"
        },
        "lowConfidenceViews": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "seconds": {
          "type": "number"
        }
      }
    },
    "resourceRequirements": {
      "ramBytes": 8589934592,
      "vramBytes": {
        "auto": 4294967296
      }
    },
    "supportedBackends": [
      "zero123plus"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_ViewGenerator",
      "operation": "validate_views",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "segment_object",
    "name": "Segment the object",
    "description": "Isolate the object in every supplied image and return its mask, an RGBA cut-out and its bounding box.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "images": {
          "type": "array",
          "title": "Input images",
          "items": {
            "type": "object",
            "title": "Input image",
            "additionalProperties": false,
            "required": [
              "file"
            ],
            "properties": {
              "file": {
                "type": "string",
                "title": "Image file",
                "x-cy-kind": "Image",
                "minLength": 1,
                "maxLength": 1024,
                "description": "Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
              },
              "name": {
                "type": "string",
                "title": "Name",
                "maxLength": 120,
                "default": "",
                "description": "Identifier used in the View Set; the file stem is used when it is empty."
              },
              "view": {
                "type": "string",
                "title": "Declared viewpoint",
                "enum": [
                  "Auto",
                  "Front",
                  "FrontRight",
                  "Right",
                  "RearRight",
                  "Rear",
                  "RearLeft",
                  "Left",
                  "FrontLeft",
                  "Top",
                  "Bottom"
                ],
                "default": "Auto",
                "x-cy-kind": "Enum",
                "description": "Declaring the viewpoint is exact and is the recommended input. Auto runs the automatic estimator, which only measures an azimuth for narrow baselines and reports its confidence."
              },
              "azimuth": {
                "type": "number",
                "title": "Azimuth",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "elevation": {
                "type": "number",
                "title": "Elevation",
                "minimum": -90,
                "maximum": 90,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "roll": {
                "type": "number",
                "title": "Roll",
                "minimum": -180,
                "maximum": 180,
                "description": "Angles in degrees. Azimuth 0 looks at the front of the object and positive values move the camera towards the object right side, so +90 is Right, -90 is Left and 180 is Rear. Positive elevation places the camera above the object."
              },
              "fov": {
                "type": "number",
                "title": "Horizontal field of view",
                "minimum": 1,
                "maximum": 179,
                "description": "Horizontal field of view in degrees, when it is known."
              }
            }
          },
          "minItems": 1,
          "maxItems": 24,
          "default": [],
          "x-cy-kind": "Array",
          "description": "One or more images of the same object. Image path: an absolute local path, or a path relative to data/inputs. The file is copied into the private job workspace automatically; no manual import is required. PNG, JPEG or WebP, at most 48 MiB and 60 megapixels."
        },
        "segmentation_backend": {
          "type": "string",
          "title": "Segmentation backend",
          "enum": [
            "sam2",
            "classical",
            "alpha"
          ],
          "default": "sam2",
          "x-cy-kind": "Enum",
          "description": "sam2 uses the local SAM 2.1 weights. classical is a GrabCut fallback that needs no model. alpha uses the alpha channel of the supplied image."
        },
        "device": {
          "type": "string",
          "title": "Compute device",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "default": "auto",
          "x-cy-kind": "Enum",
          "description": "Auto selects CUDA when a device is present. CPU works for segmentation and analysis; generation on CPU is extremely slow and is not validated."
        },
        "force_same_object": {
          "type": "boolean",
          "title": "Use the images even when they may show different objects",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Same-object verification reports suspicious images and refuses to generate from them. Enable this to proceed anyway."
        },
        "keep_input_copies": {
          "type": "boolean",
          "title": "Keep the private input copies after processing",
          "default": false,
          "x-cy-kind": "Boolean",
          "description": "Private input copies are deleted when the worker stops, including on failure and cancellation. Original files and generated results are never deleted.",
          "x-cy-ui": {
            "advanced": true
          }
        }
      },
      "required": [
        "images"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "objects",
        "directory",
        "device",
        "deviceNote",
        "seconds"
      ],
      "properties": {
        "objects": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true,
            "required": [
              "name",
              "mask",
              "rgba",
              "boundingBox",
              "method",
              "confidence"
            ],
            "properties": {
              "name": {
                "type": "string"
              },
              "source": {
                "type": "string"
              },
              "mask": {
                "type": "string"
              },
              "rgba": {
                "type": "string"
              },
              "boundingBox": {
                "type": "array",
                "items": {
                  "type": "integer"
                }
              },
              "coverage": {
                "type": "number"
              },
              "method": {
                "type": "string"
              },
              "confidence": {
                "type": "number"
              },
              "width": {
                "type": "integer"
              },
              "height": {
                "type": "integer"
              },
              "notes": {
                "type": "array",
                "items": {
                  "type": "string"
                }
              }
            }
          }
        },
        "directory": {
          "type": "string"
        },
        "device": {
          "type": "string"
        },
        "deviceNote": {
          "type": "string"
        },
        "seconds": {
          "type": "number"
        }
      }
    },
    "resourceRequirements": {
      "ramBytes": 8589934592,
      "vramBytes": {
        "auto": 4294967296
      }
    },
    "supportedBackends": [
      "sam2"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_ViewGenerator",
      "operation": "segment_object",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "mesh_to_rig",
    "name": "Rig a mesh (UniRig)",
    "description": "Predict a skeleton and skinning weights for a mesh with UniRig Articulation-XL.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mesh": {
          "type": "string",
          "minLength": 1,
          "x-cy-kind": "File"
        },
        "seed": {
          "type": "integer",
          "minimum": 0,
          "maximum": 2147483647,
          "default": 12345
        },
        "faces_target": {
          "type": "integer",
          "minimum": 500,
          "maximum": 50000,
          "default": 50000
        }
      },
      "required": [
        "mesh"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "rigged_mesh": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "skeleton": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "skin_weights": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "skeleton_fbx": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "skin_fbx": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "engine_revision": {
          "type": "string"
        }
      },
      "required": [
        "rigged_mesh",
        "skeleton",
        "skin_weights",
        "skeleton_fbx",
        "skin_fbx",
        "engine_revision"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 17179869184,
      "vramBytes": {
        "auto": 8589934592
      },
      "diskBytes": 2147483648
    },
    "supportedBackends": [
      "unirig"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Rigging",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_UniRig",
      "operation": "mesh_to_rig",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "video_to_motion",
    "name": "Video to 3D human motion (WHAM)",
    "description": "Reconstruct SMPL poses, translations and time stamps of the people in a monocular video.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "video": {
          "type": "string",
          "minLength": 1,
          "description": "Chemin relatif dans data/inputs, importe depuis ImGui."
        },
        "global_motion": {
          "type": "boolean",
          "default": false
        },
        "flip_eval": {
          "type": "boolean",
          "default": true
        },
        "refine": {
          "type": "boolean",
          "default": false
        },
        "gpu_index": {
          "type": "integer",
          "minimum": 0,
          "maximum": 7,
          "default": 0
        },
        "ram_budget_gib": {
          "type": "integer",
          "minimum": 1,
          "maximum": 128,
          "default": 8
        },
        "vram_budget_gib": {
          "type": "integer",
          "minimum": 1,
          "maximum": 80,
          "default": 12
        },
        "disk_budget_gib": {
          "type": "integer",
          "minimum": 1,
          "maximum": 500,
          "default": 4
        }
      },
      "required": [
        "video"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "motion": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "report": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "people": {
          "type": "integer",
          "minimum": 1
        },
        "coordinates": {
          "type": "string",
          "enum": [
            "world",
            "camera"
          ]
        }
      },
      "required": [
        "motion",
        "report",
        "people",
        "coordinates"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 12884901888,
      "vramBytes": {
        "auto": 8589934592
      },
      "diskBytes": 4294967296
    },
    "supportedBackends": [
      "wham"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Motion",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_WHAM",
      "operation": "reconstruct",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "video_inspect",
    "name": "Inspect a video",
    "description": "Decode every frame and report a JPEG preview and the metadata of the file.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "video": {
          "type": "string",
          "minLength": 1,
          "description": "Chemin relatif dans data/inputs, importe depuis ImGui."
        }
      },
      "required": [
        "video"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "frames": {
          "type": "integer",
          "minimum": 1
        },
        "fps": {
          "type": "number",
          "exclusiveMinimum": 0
        },
        "width": {
          "type": "integer",
          "minimum": 1
        },
        "height": {
          "type": "integer",
          "minimum": 1
        },
        "duration": {
          "type": "number"
        },
        "preview": {
          "type": "string",
          "x-cy-kind": "File"
        },
        "report": {
          "type": "string",
          "x-cy-kind": "File"
        }
      },
      "required": [
        "frames",
        "fps",
        "width",
        "height",
        "duration",
        "preview",
        "report"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 4294967296,
      "diskBytes": 2147483648
    },
    "supportedBackends": [
      "wham"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Motion",
    "x-cy-tags": [
      "ported"
    ],
    "x-cy-origin": {
      "tool": "CyTools_WHAM",
      "operation": "inspect_video",
      "note": "Schemas reused verbatim from the absorbed Tool."
    }
  },
  {
    "id": "mesh_edit",
    "name": "Edit a mesh",
    "description": "Apply a chain of geometric edits to a mesh and write the result: transforms, decimation, cleaning, hole filling, components and material stripping. Every step is deterministic and the input file is never modified.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "description": "Mesh to edit (GLB, glTF, OBJ, PLY, STL, OFF).",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "steps": {
          "type": "array",
          "description": "Edits applied in order.",
          "items": {
            "type": "object",
            "description": "One edit applied to the mesh, in order.",
            "properties": {
              "action": {
                "type": "string",
                "description": "Edit to apply.",
                "enum": [
                  "center",
                  "recenter_base",
                  "scale",
                  "scale_to_size",
                  "rotate",
                  "translate",
                  "flip_axis",
                  "swap_up_axis",
                  "decimate",
                  "subdivide",
                  "smooth",
                  "weld_vertices",
                  "remove_floaters",
                  "fill_holes",
                  "fix_normals",
                  "triangulate",
                  "split_components",
                  "merge_components",
                  "keep_largest",
                  "strip_materials",
                  "strip_uv"
                ],
                "x-cy-kind": "Enum"
              },
              "value": {
                "type": "number",
                "description": "Main value: factor for scale, angle in degrees for rotate, target ratio for decimate, distance for weld.",
                "default": 1.0,
                "x-cy-kind": "Float"
              },
              "axis": {
                "type": "string",
                "description": "Axis the edit applies to.",
                "enum": [
                  "x",
                  "y",
                  "z",
                  "all"
                ],
                "x-cy-kind": "Enum",
                "default": "y"
              },
              "vector": {
                "type": "array",
                "description": "Three numbers for translate, scale or rotate per axis.",
                "items": {
                  "type": "number"
                },
                "minItems": 3,
                "maxItems": 3
              },
              "targetFaces": {
                "type": "integer",
                "description": "Absolute face count for decimate; 0 uses \"value\" as a ratio.",
                "default": 0,
                "x-cy-kind": "Integer",
                "minimum": 0
              },
              "iterations": {
                "type": "integer",
                "description": "Iterations for smooth and subdivide.",
                "default": 1,
                "x-cy-kind": "Integer",
                "minimum": 1,
                "maximum": 10
              },
              "threshold": {
                "type": "number",
                "description": "Size threshold: minimum component size for remove_floaters, maximum hole perimeter for fill_holes.",
                "default": 0.0,
                "x-cy-kind": "Float",
                "minimum": 0.0
              }
            },
            "required": [
              "action"
            ],
            "additionalProperties": false
          },
          "minItems": 1,
          "maxItems": 32,
          "x-cy-kind": "Array"
        },
        "output_format": {
          "type": "string",
          "description": "Format of the written mesh.",
          "enum": [
            "glb",
            "gltf",
            "obj",
            "ply",
            "stl"
          ],
          "x-cy-kind": "Enum",
          "default": "glb"
        },
        "keep_materials": {
          "type": "boolean",
          "description": "Carry materials and textures over to the result when the format allows it.",
          "default": true,
          "x-cy-kind": "Boolean"
        },
        "report": {
          "type": "boolean",
          "description": "Write a JSON report with the state before and after every step.",
          "default": true,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [
        "mesh_file",
        "steps"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "description": "Edited mesh.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "report_file": {
          "type": "string",
          "description": "Report, when requested.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "preview_file": {
          "type": "string",
          "description": "Preview of the result for the 3D view.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "before": {
          "type": "object",
          "properties": {
            "vertices": {
              "type": "integer"
            },
            "faces": {
              "type": "integer"
            },
            "components": {
              "type": "integer"
            },
            "bounds": {
              "type": "array",
              "items": {
                "type": "number"
              }
            },
            "extents": {
              "type": "array",
              "items": {
                "type": "number"
              }
            },
            "isWatertight": {
              "type": "boolean"
            },
            "hasUv": {
              "type": "boolean"
            },
            "hasVertexColors": {
              "type": "boolean"
            },
            "materialCount": {
              "type": "integer"
            }
          },
          "required": [],
          "additionalProperties": false
        },
        "after": {
          "type": "object",
          "properties": {
            "vertices": {
              "type": "integer"
            },
            "faces": {
              "type": "integer"
            },
            "components": {
              "type": "integer"
            },
            "bounds": {
              "type": "array",
              "items": {
                "type": "number"
              }
            },
            "extents": {
              "type": "array",
              "items": {
                "type": "number"
              }
            },
            "isWatertight": {
              "type": "boolean"
            },
            "hasUv": {
              "type": "boolean"
            },
            "hasVertexColors": {
              "type": "boolean"
            },
            "materialCount": {
              "type": "integer"
            }
          },
          "required": [],
          "additionalProperties": false
        },
        "appliedSteps": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "mesh_file",
        "before",
        "after",
        "appliedSteps"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 4294967296,
      "diskBytes": 1073741824
    },
    "supportedBackends": [
      "meshedit"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Editing",
    "x-cy-tags": []
  },
  {
    "id": "mesh_convert",
    "name": "Convert a mesh",
    "description": "Convert a mesh between the supported formats, optionally triangulating it and embedding or extracting its textures.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "description": "Mesh to convert.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "output_format": {
          "type": "string",
          "description": "Target format.",
          "enum": [
            "glb",
            "gltf",
            "obj",
            "ply",
            "stl",
            "off"
          ],
          "x-cy-kind": "Enum",
          "default": "glb"
        },
        "triangulate": {
          "type": "boolean",
          "description": "Triangulate faces during the conversion.",
          "default": false,
          "x-cy-kind": "Boolean"
        },
        "embed_textures": {
          "type": "boolean",
          "description": "Embed the textures in the file when the format allows it.",
          "default": true,
          "x-cy-kind": "Boolean"
        },
        "scale": {
          "type": "number",
          "description": "Uniform scale applied during the conversion.",
          "default": 1.0,
          "x-cy-kind": "Float",
          "minimum": 1e-06
        }
      },
      "required": [
        "mesh_file"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "description": "Converted mesh.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "textures": {
          "type": "array",
          "description": "Textures written next to the mesh.",
          "items": {
            "type": "string",
            "maxLength": 1024
          },
          "maxItems": 64,
          "x-cy-kind": "Files"
        },
        "vertices": {
          "type": "integer"
        },
        "faces": {
          "type": "integer"
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "mesh_file"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 4294967296,
      "diskBytes": 1073741824
    },
    "supportedBackends": [
      "meshedit"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Editing",
    "x-cy-tags": []
  },
  {
    "id": "prepare_subject",
    "name": "Prepare the subject (shared front end)",
    "description": "Cut the subject out of every view once, at a common scale, and measure where each photograph was taken from. The result is a subject set that every reconstruction backend can consume, instead of each one carrying its own background remover and its own camera estimate.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "front": {
          "type": "string",
          "description": "Reference view of the subject. Optional when images are given.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "right": {
          "type": "string",
          "description": "Right side view.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "left": {
          "type": "string",
          "description": "Left side view.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "back": {
          "type": "string",
          "description": "Back view.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "images": {
          "type": "array",
          "description": "Views of the same subject. Without a front view, the role of each is read from its file name (front, right, left, back, or face, droite, gauche, dos); the first one without a role becomes the front.",
          "items": {
            "type": "string",
            "maxLength": 1024
          },
          "maxItems": 16,
          "x-cy-kind": "Files"
        },
        "common_framing": {
          "type": "boolean",
          "description": "Cut every view at one common scale. Required by a multi-view fusion: framing each view on its own scales an elongated object differently per view.",
          "default": true,
          "x-cy-kind": "Boolean"
        },
        "measure_camera": {
          "type": "boolean",
          "description": "Measure the azimuth of each view instead of assuming a regular turntable.",
          "default": true,
          "x-cy-kind": "Boolean"
        },
        "contact_sheet": {
          "type": "boolean",
          "description": "Write a contact sheet of the prepared views.",
          "default": true,
          "x-cy-kind": "Boolean"
        },
        "gpu": {
          "type": "integer",
          "description": "GPU index.",
          "default": 0,
          "x-cy-kind": "Integer",
          "minimum": 0,
          "maximum": 15,
          "x-cy-ui": {
            "advanced": true
          }
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "subject_set": {
          "type": "string",
          "description": "Folder holding the prepared views and their description.",
          "x-cy-kind": "Directory"
        },
        "subject_file": {
          "type": "string",
          "description": "The subject description (JSON).",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "views": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "contact_sheet": {
          "type": "string",
          "description": "Contact sheet of the prepared views.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "camera": {
          "type": "object",
          "properties": {},
          "required": [],
          "additionalProperties": true
        },
        "viewCount": {
          "type": "integer"
        },
        "commonFraming": {
          "type": "boolean"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "subject_set",
        "subject_file",
        "views",
        "viewCount"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 6442450944,
      "vramBytes": {
        "auto": 4294967296
      },
      "diskBytes": 536870912
    },
    "supportedBackends": [
      "birefnet",
      "sam2"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": []
  },
  {
    "id": "complete_subject",
    "name": "Complete the subject with generated views (Wonder3D)",
    "description": "From one picture, generate the right, left and back views with Wonder3D around the vertical axis of the picture, then cut the four views out at one common scale: a subject set for the four-view path of LocalMesh. Only for a level front view: with a three-quarter or top view the generated views are tilted and the fusion deforms the object. The generated views are marked as such, and LocalMesh measures their angles itself.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "image": {
          "type": "string",
          "description": "Reference picture of the subject (the front).",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "subject_set": {
          "type": "string",
          "description": "Folder produced by prepare_subject; its front cut-out is used.",
          "x-cy-kind": "Directory",
          "default": ""
        },
        "seed": {
          "type": "integer",
          "description": "Wonder3D random seed.",
          "default": 42,
          "x-cy-kind": "Integer",
          "minimum": 0,
          "maximum": 2147483647
        },
        "steps": {
          "type": "integer",
          "description": "Diffusion steps of Wonder3D.",
          "default": 50,
          "x-cy-kind": "Integer",
          "minimum": 10,
          "maximum": 100,
          "x-cy-ui": {
            "advanced": true
          }
        },
        "guidance": {
          "type": "number",
          "description": "Guidance scale of Wonder3D.",
          "default": 3.0,
          "x-cy-kind": "Float",
          "minimum": 1.0,
          "maximum": 10.0,
          "x-cy-ui": {
            "advanced": true
          }
        },
        "gpu": {
          "type": "integer",
          "description": "GPU index.",
          "default": 0,
          "x-cy-kind": "Integer",
          "minimum": 0,
          "maximum": 7,
          "x-cy-ui": {
            "advanced": true
          }
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "subject_set": {
          "type": "string",
          "description": "The four cut-outs and subject.json.",
          "x-cy-kind": "Directory",
          "maxLength": 1024
        },
        "subject_file": {
          "type": "string",
          "description": "subject.json.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "contact_sheet": {
          "type": "string",
          "description": "The four views side by side.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "views": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "viewCount": {
          "type": "integer"
        },
        "generated": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "generator": {
          "type": "string"
        },
        "wonder3d_folder": {
          "type": "string",
          "description": "The six raw Wonder3D views and their normal maps.",
          "x-cy-kind": "Directory",
          "maxLength": 1024
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "subject_set",
        "subject_file",
        "views"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 12884901888,
      "vramBytes": {
        "auto": 10737418240
      },
      "diskBytes": 1073741824
    },
    "supportedBackends": [
      "wonder3d"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Views",
    "x-cy-tags": []
  },
  {
    "id": "image_to_mesh_hi3dgen",
    "name": "Image to mesh (Hi3DGen)",
    "description": "Hi3DGen (Stable-X): the picture becomes a sharp normal map (StableNormal YOSO), and a TRELLIS v1 retrained on normal maps turns that normal map into a mesh. Geometry only, on a 256 grid, in the same frame as the LocalMesh output: texture it with \"Texture a mesh for its own topology\", or regenerate its detail on the 1536 grid first with \"Refine a mesh\". A picture without transparency is cut out first with the shared front end.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "image": {
          "type": "string",
          "description": "Picture of the subject. With an alpha channel it is used as it is; otherwise it is cut out with BiRefNet first.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "subject_set": {
          "type": "string",
          "description": "Folder produced by prepare_subject or complete_subject: its front cut-out is used.",
          "x-cy-kind": "Directory",
          "default": ""
        },
        "seed": {
          "type": "integer",
          "description": "Seed (-1 draws one).",
          "default": -1,
          "x-cy-kind": "Seed",
          "minimum": -1,
          "maximum": 2147483647
        },
        "normal_resolution": {
          "type": "integer",
          "description": "Resolution of the normal map estimation.",
          "default": 768,
          "x-cy-kind": "Integer",
          "enum": [
            512,
            768,
            1024
          ],
          "title": "Normal map resolution"
        },
        "ss_steps": {
          "type": "integer",
          "description": "Sampling steps of the sparse structure.",
          "default": 50,
          "x-cy-kind": "Integer",
          "minimum": 10,
          "maximum": 100,
          "x-cy-ui": {
            "advanced": true
          },
          "title": "Structure steps"
        },
        "ss_guidance": {
          "type": "number",
          "description": "Guidance of the sparse structure.",
          "default": 3.0,
          "x-cy-kind": "Float",
          "minimum": 0.0,
          "maximum": 10.0,
          "x-cy-ui": {
            "advanced": true
          },
          "title": "Structure guidance"
        },
        "slat_steps": {
          "type": "integer",
          "description": "Sampling steps of the structured latent.",
          "default": 6,
          "x-cy-kind": "Integer",
          "minimum": 2,
          "maximum": 50,
          "x-cy-ui": {
            "advanced": true
          },
          "title": "Detail steps"
        },
        "slat_guidance": {
          "type": "number",
          "description": "Guidance of the structured latent.",
          "default": 3.0,
          "x-cy-kind": "Float",
          "minimum": 0.0,
          "maximum": 10.0,
          "x-cy-ui": {
            "advanced": true
          },
          "title": "Detail guidance"
        },
        "origin_at_base": {
          "type": "boolean",
          "description": "Put the base of the object on the ground plane.",
          "default": true,
          "x-cy-kind": "Boolean"
        },
        "gpu": {
          "type": "integer",
          "description": "GPU index.",
          "default": 0,
          "x-cy-kind": "Integer",
          "minimum": 0,
          "maximum": 7,
          "x-cy-ui": {
            "advanced": true
          }
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "file": {
          "type": "string",
          "description": "The mesh (GLB, geometry only).",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "normal_file": {
          "type": "string",
          "description": "The normal map the geometry was generated from.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "prepared_file": {
          "type": "string",
          "description": "The cut-out, cropped and padded as the model saw it.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "subject_set": {
          "type": "string",
          "description": "The subject set used, when one was prepared.",
          "x-cy-kind": "Directory",
          "maxLength": 1024
        },
        "report": {
          "type": "string",
          "description": "hi3dgen-report.json.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "seed": {
          "type": "integer"
        },
        "faces": {
          "type": "integer"
        },
        "vertices": {
          "type": "integer"
        },
        "peak_vram_gb": {
          "type": "number"
        },
        "seconds": {
          "type": "number"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "file",
        "normal_file"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 17179869184,
      "vramBytes": {
        "auto": 12884901888
      },
      "diskBytes": 1073741824
    },
    "supportedBackends": [
      "hi3dgen"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Reconstruction",
    "x-cy-tags": []
  },
  {
    "id": "refine_mesh",
    "name": "Refine a mesh with TRELLIS.2 (LocalMesh)",
    "description": "Regenerate the geometric detail of an existing mesh, keeping its overall shape: the mesh is encoded, its occupancy becomes the structure, and TRELLIS.2 samples the shape again on it from the reference picture, up to the 1536 grid. LocalMesh's own cleaning chain then closes the holes, removes the debris and brings it to the face budget, in the frame and at the scale of the input. Geometry only: texture the result with \"Texture a mesh for its own topology\".",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "description": "Mesh to refine, Y-up and facing like the LocalMesh output.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "subject_set": {
          "type": "string",
          "description": "Folder produced by prepare_subject or complete_subject: the reference cut-out.",
          "x-cy-kind": "Directory",
          "default": ""
        },
        "image": {
          "type": "string",
          "description": "Reference picture, when there is no subject set; it is cut out here.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "resolution": {
          "type": "integer",
          "description": "Grid the shape is sampled on again. 1536 needs a 24 GB card and is lowered by steps of 128 when the shape has too many tokens.",
          "default": 1536,
          "x-cy-kind": "Integer",
          "enum": [
            1024,
            1536
          ]
        },
        "target_faces": {
          "type": "integer",
          "description": "Face budget of the result; 0 takes the recipe of that grid (250 000 on 1024, 400 000 on 1536).",
          "default": 0,
          "x-cy-kind": "Integer",
          "minimum": 0,
          "maximum": 1000000
        },
        "use_all_views": {
          "type": "boolean",
          "description": "Condition on every view of the subject set, not only the front. Experimental.",
          "default": false,
          "x-cy-kind": "Boolean"
        },
        "steps": {
          "type": "integer",
          "description": "Sampling steps of the shape model.",
          "default": 16,
          "x-cy-kind": "Integer",
          "minimum": 4,
          "maximum": 50,
          "x-cy-ui": {
            "advanced": true
          }
        },
        "guidance": {
          "type": "number",
          "description": "Shape guidance; 0 keeps the weights' own value.",
          "default": 0.0,
          "x-cy-kind": "Float",
          "minimum": 0.0,
          "maximum": 15.0,
          "x-cy-ui": {
            "advanced": true
          }
        },
        "seed": {
          "type": "integer",
          "description": "Seed (-1 draws one).",
          "default": -1,
          "x-cy-kind": "Seed",
          "minimum": -1,
          "maximum": 2147483647
        },
        "up_axis": {
          "type": "string",
          "description": "Up axis of the input mesh.",
          "enum": [
            "y",
            "z"
          ],
          "x-cy-kind": "Enum",
          "default": "y",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "gpu": {
          "type": "integer",
          "description": "GPU index.",
          "default": 0,
          "x-cy-kind": "Integer",
          "minimum": 0,
          "maximum": 7,
          "x-cy-ui": {
            "advanced": true
          }
        }
      },
      "required": [
        "mesh_file"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "file": {
          "type": "string",
          "description": "The refined mesh (GLB, geometry only).",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "report": {
          "type": "string",
          "description": "refine-report.json.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "seed": {
          "type": "integer"
        },
        "grid_resolution": {
          "type": "integer"
        },
        "token_cap": {
          "type": "integer"
        },
        "faces": {
          "type": "integer"
        },
        "vertices": {
          "type": "integer"
        },
        "peak_vram_gb": {
          "type": "number"
        },
        "seconds": {
          "type": "number"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "file",
        "grid_resolution"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 25769803776,
      "vramBytes": {
        "auto": 25769803776
      },
      "diskBytes": 2147483648
    },
    "supportedBackends": [
      "trellis"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Editing",
    "x-cy-tags": []
  },
  {
    "id": "texture_mesh",
    "name": "Texture a mesh for its own topology (LocalMesh)",
    "description": "Give a remeshed model — QuadWild quads, a retopology, any mesh aligned with the reference — a texture made for that exact topology. \"generate\" asks TRELLIS.2 to generate it on this mesh from the reference picture, as LocalMesh does on its own mesh; \"transfer\" re-projects the texture of the detailed model instead, with no model. The detailed model, when given, is also baked into a normal map. Quads are kept in the OBJ; the GLB is triangulated, as glTF requires.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "mesh_file": {
          "type": "string",
          "description": "Mesh to texture (OBJ keeps its quads; GLB, PLY, STL are read as triangles). Y-up, facing like the LocalMesh output.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "subject_set": {
          "type": "string",
          "description": "Folder produced by prepare_subject or complete_subject: the reference cut-out, and the other views for multi-view texturing.",
          "x-cy-kind": "Directory",
          "default": ""
        },
        "image": {
          "type": "string",
          "description": "Reference picture, when there is no subject set; it is cut out here.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "detail_mesh": {
          "type": "string",
          "description": "Detailed model aligned with this mesh (the LocalMesh output): baked into the normal map, and the source of \"transfer\".",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "texture_source": {
          "type": "string",
          "description": "generate: TRELLIS.2 generates the texture on this mesh. transfer: the texture of the detailed model is re-projected.",
          "enum": [
            "generate",
            "transfer"
          ],
          "x-cy-kind": "Enum",
          "default": "generate"
        },
        "texture_size": {
          "type": "integer",
          "description": "Side of the atlas in pixels.",
          "default": 4096,
          "x-cy-kind": "Integer",
          "enum": [
            1024,
            2048,
            4096,
            8192
          ]
        },
        "multiview_texture": {
          "type": "boolean",
          "description": "Guide the texture with every view of the subject set, not only the front. Experimental: never measured upstream.",
          "default": false,
          "x-cy-kind": "Boolean"
        },
        "resolution": {
          "type": "integer",
          "description": "Texture model grid: 512 uses the 512 model, 1024 the 1024 one.",
          "default": 1024,
          "x-cy-kind": "Integer",
          "x-cy-ui": {
            "advanced": true
          },
          "enum": [
            512,
            1024
          ]
        },
        "steps": {
          "type": "integer",
          "description": "Sampling steps of the texture model.",
          "default": 16,
          "x-cy-kind": "Integer",
          "minimum": 4,
          "maximum": 50,
          "x-cy-ui": {
            "advanced": true
          }
        },
        "guidance": {
          "type": "number",
          "description": "Guidance of the texture model.",
          "default": 5.0,
          "x-cy-kind": "Float",
          "minimum": 1.0,
          "maximum": 12.0,
          "x-cy-ui": {
            "advanced": true
          }
        },
        "seed": {
          "type": "integer",
          "description": "Seed (-1 draws one).",
          "default": -1,
          "x-cy-kind": "Seed",
          "minimum": -1,
          "maximum": 2147483647
        },
        "up_axis": {
          "type": "string",
          "description": "Up axis of the input mesh.",
          "enum": [
            "y",
            "z"
          ],
          "x-cy-kind": "Enum",
          "default": "y",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "uv_padding": {
          "type": "integer",
          "description": "Padding between UV islands, in texels.",
          "default": 4,
          "x-cy-kind": "Integer",
          "minimum": 1,
          "maximum": 32,
          "x-cy-ui": {
            "advanced": true
          }
        },
        "gpu": {
          "type": "integer",
          "description": "GPU index.",
          "default": 0,
          "x-cy-kind": "Integer",
          "minimum": 0,
          "maximum": 7,
          "x-cy-ui": {
            "advanced": true
          }
        }
      },
      "required": [
        "mesh_file"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "file": {
          "type": "string",
          "description": "Textured GLB (triangulated, PBR with normal map).",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "obj_file": {
          "type": "string",
          "description": "Textured OBJ that keeps the quads, with its MTL.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "base_color_file": {
          "type": "string",
          "description": "Base colour map.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "normal_file": {
          "type": "string",
          "description": "Tangent-space normal map, when a detailed model was given.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "roughness_file": {
          "type": "string",
          "description": "Roughness map.",
          "x-cy-kind": "Image",
          "maxLength": 1024
        },
        "report": {
          "type": "string",
          "description": "texture-report.json.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "seed": {
          "type": "integer"
        },
        "faces": {
          "type": "integer"
        },
        "polygons": {
          "type": "integer"
        },
        "polygons_kept": {
          "type": "integer"
        },
        "polygons_split": {
          "type": "integer"
        },
        "texture_size": {
          "type": "integer"
        },
        "texels_per_triangle": {
          "type": "number"
        },
        "peak_vram_gb": {
          "type": "number"
        },
        "seconds": {
          "type": "number"
        },
        "notes": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "file",
        "obj_file",
        "base_color_file"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 17179869184,
      "vramBytes": {
        "auto": 10737418240
      },
      "diskBytes": 1073741824
    },
    "supportedBackends": [
      "trellis"
    ],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Texturing",
    "x-cy-tags": []
  },
  {
    "id": "run_workflow",
    "name": "Run a workflow",
    "description": "Run a saved chain of operations on one input or on every file of a folder. Each step is submitted as a real job on the same runtime as the interface, the CLI and MCP.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "workflow_name": {
          "type": "string",
          "description": "Name of a workflow saved in data/workflows.",
          "x-cy-kind": "String",
          "default": ""
        },
        "workflow": {
          "type": "object",
          "description": "Inline workflow document, instead of a saved name.",
          "properties": {
            "name": {
              "type": "string",
              "description": "Name of the workflow.",
              "x-cy-kind": "String",
              "default": ""
            },
            "description": {
              "type": "string",
              "description": "What the workflow does.",
              "x-cy-kind": "MultilineString",
              "default": ""
            },
            "input_mode": {
              "type": "string",
              "description": "What a folder given as input means. each: the workflow runs once per file. together: it runs once, and its first step receives every file as one list: the photographs of one subject, whose roles prepare_subject reads from the file names.",
              "enum": [
                "each",
                "together"
              ],
              "x-cy-kind": "Enum",
              "default": "each"
            },
            "steps": {
              "type": "array",
              "items": {
                "type": "object",
                "description": "One operation of the workflow.",
                "properties": {
                  "operation": {
                    "type": "string",
                    "description": "Operation id, as declared by this manifest.",
                    "x-cy-kind": "String"
                  },
                  "backend": {
                    "type": "string",
                    "description": "Backend id, when the operation supports several.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "parameters": {
                    "type": "object",
                    "description": "Parameters of the operation.",
                    "additionalProperties": true
                  },
                  "input_from": {
                    "type": "string",
                    "description": "Step id whose output feeds this step; empty means the workflow input.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "input_field": {
                    "type": "string",
                    "description": "Output field of that step to use as the input.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "input_to": {
                    "type": "string",
                    "description": "Parameter of this step that receives it; empty uses the field the operation normally reads its input from.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "extra_inputs": {
                    "type": "array",
                    "maxItems": 8,
                    "default": [],
                    "description": "More values taken from earlier steps, when one input is not enough: a retexturing step needs the new topology, the detailed original and the prepared views.",
                    "items": {
                      "type": "object",
                      "additionalProperties": false,
                      "required": [
                        "to"
                      ],
                      "properties": {
                        "from": {
                          "type": "string",
                          "description": "Earlier step id, or @input for the workflow input.",
                          "x-cy-kind": "String"
                        },
                        "field": {
                          "type": "string",
                          "description": "Output field of that step; empty takes its main output.",
                          "x-cy-kind": "String",
                          "default": ""
                        },
                        "to": {
                          "type": "string",
                          "description": "Parameter of this step that receives it.",
                          "x-cy-kind": "String"
                        }
                      }
                    }
                  },
                  "id": {
                    "type": "string",
                    "description": "Identifier of this step inside the workflow.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "enabled": {
                    "type": "boolean",
                    "description": "Run this step.",
                    "default": true,
                    "x-cy-kind": "Boolean"
                  },
                  "continue_on_error": {
                    "type": "boolean",
                    "description": "Keep going when this step fails: what it received is handed on, as when it is switched off, and the failure is listed in the report.",
                    "default": false,
                    "x-cy-kind": "Boolean"
                  }
                },
                "required": [
                  "operation"
                ],
                "additionalProperties": false
              },
              "minItems": 1,
              "maxItems": 32
            }
          },
          "required": [
            "steps"
          ],
          "additionalProperties": false
        },
        "input_file": {
          "type": "string",
          "description": "Input of the first step.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "input_folder": {
          "type": "string",
          "description": "Folder to process instead of a single file.",
          "x-cy-kind": "Directory",
          "default": ""
        },
        "input_pattern": {
          "type": "string",
          "description": "Glob applied inside the folder.",
          "x-cy-kind": "String",
          "default": "*"
        },
        "input_mode": {
          "type": "string",
          "description": "Overrides the input mode of the workflow: each (one run per file) or together (one run with every file). Empty: the workflow decides.",
          "enum": [
            "",
            "each",
            "together"
          ],
          "x-cy-kind": "Enum",
          "default": "",
          "x-cy-ui": {
            "advanced": true
          }
        },
        "keep_intermediate": {
          "type": "boolean",
          "description": "Keep the output of every step, not only the last one.",
          "default": true,
          "x-cy-kind": "Boolean"
        },
        "stop_on_error": {
          "type": "boolean",
          "description": "Stop the whole workflow at the first failed step.",
          "default": true,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "results": {
          "type": "array",
          "description": "One entry per input processed.",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "outputs": {
          "type": "array",
          "description": "Final files produced by the workflow.",
          "items": {
            "type": "string",
            "maxLength": 1024
          },
          "maxItems": 64,
          "x-cy-kind": "Files"
        },
        "report_file": {
          "type": "string",
          "description": "Report of the run.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "stepCount": {
          "type": "integer"
        },
        "inputCount": {
          "type": "integer"
        },
        "failedSteps": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "seconds": {
          "type": "number"
        }
      },
      "required": [
        "results",
        "outputs",
        "stepCount",
        "inputCount"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 1073741824
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Workflow",
    "x-cy-tags": []
  },
  {
    "id": "save_workflow",
    "name": "Save a workflow",
    "description": "Write a workflow document to data/workflows so that the interface, the CLI and MCP can run it by name.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "name": {
          "type": "string",
          "description": "Name of the workflow.",
          "x-cy-kind": "String"
        },
        "workflow": {
          "type": "object",
          "description": "The workflow document.",
          "properties": {
            "name": {
              "type": "string",
              "description": "Name of the workflow.",
              "x-cy-kind": "String",
              "default": ""
            },
            "description": {
              "type": "string",
              "description": "What the workflow does.",
              "x-cy-kind": "MultilineString",
              "default": ""
            },
            "input_mode": {
              "type": "string",
              "description": "What a folder given as input means. each: the workflow runs once per file. together: it runs once, and its first step receives every file as one list: the photographs of one subject, whose roles prepare_subject reads from the file names.",
              "enum": [
                "each",
                "together"
              ],
              "x-cy-kind": "Enum",
              "default": "each"
            },
            "steps": {
              "type": "array",
              "items": {
                "type": "object",
                "description": "One operation of the workflow.",
                "properties": {
                  "operation": {
                    "type": "string",
                    "description": "Operation id, as declared by this manifest.",
                    "x-cy-kind": "String"
                  },
                  "backend": {
                    "type": "string",
                    "description": "Backend id, when the operation supports several.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "parameters": {
                    "type": "object",
                    "description": "Parameters of the operation.",
                    "additionalProperties": true
                  },
                  "input_from": {
                    "type": "string",
                    "description": "Step id whose output feeds this step; empty means the workflow input.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "input_field": {
                    "type": "string",
                    "description": "Output field of that step to use as the input.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "input_to": {
                    "type": "string",
                    "description": "Parameter of this step that receives it; empty uses the field the operation normally reads its input from.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "extra_inputs": {
                    "type": "array",
                    "maxItems": 8,
                    "default": [],
                    "description": "More values taken from earlier steps, when one input is not enough: a retexturing step needs the new topology, the detailed original and the prepared views.",
                    "items": {
                      "type": "object",
                      "additionalProperties": false,
                      "required": [
                        "to"
                      ],
                      "properties": {
                        "from": {
                          "type": "string",
                          "description": "Earlier step id, or @input for the workflow input.",
                          "x-cy-kind": "String"
                        },
                        "field": {
                          "type": "string",
                          "description": "Output field of that step; empty takes its main output.",
                          "x-cy-kind": "String",
                          "default": ""
                        },
                        "to": {
                          "type": "string",
                          "description": "Parameter of this step that receives it.",
                          "x-cy-kind": "String"
                        }
                      }
                    }
                  },
                  "id": {
                    "type": "string",
                    "description": "Identifier of this step inside the workflow.",
                    "x-cy-kind": "String",
                    "default": ""
                  },
                  "enabled": {
                    "type": "boolean",
                    "description": "Run this step.",
                    "default": true,
                    "x-cy-kind": "Boolean"
                  },
                  "continue_on_error": {
                    "type": "boolean",
                    "description": "Keep going when this step fails: what it received is handed on, as when it is switched off, and the failure is listed in the report.",
                    "default": false,
                    "x-cy-kind": "Boolean"
                  }
                },
                "required": [
                  "operation"
                ],
                "additionalProperties": false
              },
              "minItems": 1,
              "maxItems": 32
            }
          },
          "required": [
            "steps"
          ],
          "additionalProperties": false
        },
        "overwrite": {
          "type": "boolean",
          "description": "Replace an existing workflow with the same name.",
          "default": false,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [
        "name",
        "workflow"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "file": {
          "type": "string",
          "description": "Saved document.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "name": {
          "type": "string"
        },
        "stepCount": {
          "type": "integer"
        }
      },
      "required": [
        "file",
        "name",
        "stepCount"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": false,
    "x-cy-category": "Workflow",
    "x-cy-tags": []
  },
  {
    "id": "list_workflows",
    "name": "List the workflows",
    "description": "List the workflows saved in data/workflows with their steps and the operations they use.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "include_steps": {
          "type": "boolean",
          "description": "Include the full step list of every workflow.",
          "default": false,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "workflows": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "directory": {
          "type": "string",
          "description": "Where the workflows are stored.",
          "x-cy-kind": "String"
        }
      },
      "required": [
        "workflows",
        "directory"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 67108864
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": false,
    "x-cy-category": "Workflow",
    "x-cy-tags": []
  },
  {
    "id": "install_engine",
    "name": "Install or repair an engine",
    "description": "Create or repair one of the engine environments declared in app/engines.json, including the upstream sources it needs. Downloads happen here, never during an inference job.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "engine": {
          "type": "string",
          "description": "Engine to install.",
          "enum": [
            "geometry",
            "torch-cu124",
            "trellis",
            "diffusion",
            "wonder3d",
            "syncdreamer",
            "wham",
            "hi3dgen"
          ],
          "x-cy-kind": "Enum"
        },
        "device": {
          "type": "string",
          "description": "Build the CUDA variant or the CPU variant when the engine offers one.",
          "enum": [
            "auto",
            "cuda",
            "cpu"
          ],
          "x-cy-kind": "Enum",
          "default": "auto"
        },
        "repair": {
          "type": "boolean",
          "description": "Reinstall even when the engine reports itself as installed.",
          "default": false,
          "x-cy-kind": "Boolean"
        },
        "sources_only": {
          "type": "boolean",
          "description": "Only fetch or update the upstream sources.",
          "default": false,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [
        "engine"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "engine": {
          "type": "string"
        },
        "state": {
          "type": "string"
        },
        "python": {
          "type": "string"
        },
        "torch": {
          "type": "string"
        },
        "cuda": {
          "type": "boolean"
        },
        "log_file": {
          "type": "string",
          "description": "Full installation log.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "sources": {
          "type": "object",
          "additionalProperties": true
        },
        "seconds": {
          "type": "number"
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "engine",
        "state"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 2147483648,
      "diskBytes": 12884901888
    },
    "supportedBackends": [],
    "permissions": [
      "network"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "install_model",
    "name": "Install or repair a model",
    "description": "Download the weights of a model that is declared but absent, into data/models. Files whose licence is accepted in person are never downloaded here: the answer names them, and import_model_file puts them in place once obtained.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "model": {
          "type": "string",
          "description": "Model identifier, as list_models reports it.",
          "x-cy-kind": "String"
        },
        "repair": {
          "type": "boolean",
          "description": "Download again even when the files are already present.",
          "default": false,
          "x-cy-kind": "Boolean"
        },
        "skip_optional": {
          "type": "boolean",
          "description": "Leave the optional files out (global motion for WHAM).",
          "default": false,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [
        "model"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "model": {
          "type": "string"
        },
        "state": {
          "type": "string"
        },
        "directory": {
          "type": "string",
          "description": "Where the model was installed.",
          "x-cy-kind": "Directory",
          "maxLength": 1024
        },
        "missingFiles": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "manualFiles": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "log_file": {
          "type": "string",
          "description": "Full download log.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "seconds": {
          "type": "number"
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "model",
        "state"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 1073741824,
      "diskBytes": 8589934592
    },
    "supportedBackends": [],
    "permissions": [
      "network"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "import_model_file",
    "name": "Import a licensed model file",
    "description": "Put in place a file the user downloaded themselves after accepting its licence, such as the SMPL body model. The application never asks for the credentials of those sites; it checks the file, copies it into data/models and records its hash.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "model": {
          "type": "string",
          "description": "Model identifier, as list_models reports it.",
          "x-cy-kind": "String"
        },
        "file": {
          "type": "string",
          "description": "The file downloaded from the official page (.pkl, or the .zip holding it).",
          "x-cy-kind": "String"
        },
        "target": {
          "type": "string",
          "description": "Which declared file this is, when the model expects several.",
          "x-cy-kind": "String",
          "default": ""
        }
      },
      "required": [
        "model",
        "file"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "model": {
          "type": "string"
        },
        "state": {
          "type": "string"
        },
        "file": {
          "type": "string",
          "description": "The installed file.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "sizeBytes": {
          "type": "integer"
        },
        "missingFiles": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "model",
        "file",
        "state"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 536870912,
      "diskBytes": 536870912
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "update_status",
    "name": "Update state",
    "description": "Where the three streams stand: the application version and its repository, what is staged, what is pending for the next start, the backups kept, the engines and their pinned revisions, and the model catalogue. Reads local files only.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "application": {
          "type": "object",
          "additionalProperties": true
        },
        "pending": {
          "type": [
            "object",
            "null"
          ],
          "additionalProperties": true
        },
        "lastApplied": {
          "type": [
            "object",
            "null"
          ],
          "additionalProperties": true
        },
        "staged": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "backups": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "engines": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "models": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        }
      },
      "required": [
        "application"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 134217728
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": false,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "check_update",
    "name": "Check for an update",
    "description": "Ask the configured GitHub repository for its latest release and compare it with the installed version. The engines and the weights streams answer from local files: they are updated by reinstalling an engine or a model, not by a release.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "stream": {
          "type": "string",
          "description": "Which stream to check.",
          "enum": [
            "application",
            "engines",
            "models"
          ],
          "x-cy-kind": "Enum",
          "default": "application"
        },
        "repository": {
          "type": "string",
          "description": "GitHub repository owner/name; saved in data/settings/updates.json.",
          "x-cy-kind": "String",
          "default": ""
        },
        "release_file": {
          "type": "string",
          "description": "A release description already on disk, instead of asking GitHub (used by the tests).",
          "x-cy-kind": "File",
          "default": ""
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "stream": {
          "type": "string"
        },
        "updateAvailable": {
          "type": "boolean"
        },
        "message": {
          "type": "string"
        },
        "report": {
          "type": "object",
          "additionalProperties": true
        }
      },
      "required": [
        "stream",
        "report"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 268435456
    },
    "supportedBackends": [],
    "permissions": [
      "network"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "stage_update",
    "name": "Stage an update",
    "description": "Download or copy a release archive, check its SHA-256 when one is given, unpack it under runtime/updates and verify it holds this Tool and no data folder. Nothing is activated: the running application is untouched.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "source": {
          "type": "string",
          "description": "URL of the release asset, or a local .zip.",
          "x-cy-kind": "String"
        },
        "sha256": {
          "type": "string",
          "description": "Expected SHA-256 of the archive; refused when it differs.",
          "x-cy-kind": "String",
          "default": ""
        },
        "version": {
          "type": "string",
          "description": "Name of the staging folder; defaults to the archive digest.",
          "x-cy-kind": "String",
          "default": ""
        }
      },
      "required": [
        "source"
      ],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "staged": {
          "type": "string",
          "description": "Where the update was unpacked.",
          "x-cy-kind": "Directory",
          "maxLength": 1024
        },
        "version": {
          "type": "string"
        },
        "sha256": {
          "type": "string"
        },
        "stream": {
          "type": "string"
        },
        "source": {
          "type": "string"
        },
        "files": {
          "type": "integer"
        },
        "archiveBytes": {
          "type": "integer"
        },
        "stagedAt": {
          "type": "string"
        },
        "verified": {
          "type": "object",
          "additionalProperties": true
        }
      },
      "required": [
        "staged",
        "version"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 536870912,
      "diskBytes": 1073741824
    },
    "supportedBackends": [],
    "permissions": [
      "network"
    ],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "activate_update",
    "name": "Activate a staged update",
    "description": "Verify a staged update once more and record the swap for the next start. The folders are exchanged by a separate process before the application loads, so the running code is never replaced underneath itself, the previous app folder is kept as a backup, and data/ is not touched.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "staged": {
          "type": "string",
          "description": "Staged folder; the most recent one when left empty.",
          "x-cy-kind": "Directory",
          "default": ""
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "pending": {
          "type": "string",
          "description": "The recorded request.",
          "x-cy-kind": "File",
          "maxLength": 1024
        },
        "restartRequired": {
          "type": "boolean"
        },
        "mode": {
          "type": "string"
        },
        "version": {
          "type": "string"
        },
        "fromVersion": {
          "type": "string"
        },
        "source": {
          "type": "string"
        },
        "requestedAt": {
          "type": "string"
        },
        "verified": {
          "type": "object",
          "additionalProperties": true
        }
      },
      "required": [
        "pending",
        "restartRequired"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 268435456
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "rollback_update",
    "name": "Roll back to a backup",
    "description": "Record the reverse swap: the next start restores a kept backup of the app folder. Cancelling instead drops a pending request. Your data is never part of either move.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "backup": {
          "type": "string",
          "description": "Backup folder to restore; the most recent one when left empty.",
          "x-cy-kind": "Directory",
          "default": ""
        },
        "cancel": {
          "type": "boolean",
          "description": "Drop the pending request instead of rolling back.",
          "default": false,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "pending": {
          "type": "string"
        },
        "restartRequired": {
          "type": "boolean"
        },
        "mode": {
          "type": "string"
        },
        "version": {
          "type": "string"
        },
        "fromVersion": {
          "type": "string"
        },
        "source": {
          "type": "string"
        },
        "cancelled": {
          "type": "boolean"
        },
        "requestedAt": {
          "type": "string"
        }
      },
      "required": [
        "restartRequired"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 268435456
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": true,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "diagnose",
    "name": "Diagnose the installation",
    "description": "Report the state of every engine, backend, native program and model: what is installed, what is missing, and which device each backend would really use.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "engine": {
          "type": "string",
          "description": "Restrict the report to one engine.",
          "x-cy-kind": "String",
          "default": ""
        },
        "deep": {
          "type": "boolean",
          "description": "Also start each installed engine to report its real torch and device.",
          "default": false,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "engines": {
          "type": "object",
          "additionalProperties": true
        },
        "backends": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "models": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "natives": {
          "type": "object",
          "additionalProperties": true
        },
        "platform": {
          "type": "object",
          "additionalProperties": true
        },
        "warnings": {
          "type": "array",
          "items": {
            "type": "string"
          }
        }
      },
      "required": [
        "engines",
        "backends",
        "models"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 536870912
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": false,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  },
  {
    "id": "list_models",
    "name": "List the models",
    "description": "List every model of the catalogue with its family, its engine, its size on disk, its licence and whether it is installed.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "family": {
          "type": "string",
          "description": "Restrict to one family.",
          "x-cy-kind": "String",
          "default": ""
        },
        "installed_only": {
          "type": "boolean",
          "description": "Only the models present on disk.",
          "default": false,
          "x-cy-kind": "Boolean"
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "outputSchema": {
      "type": "object",
      "properties": {
        "models": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": true
          }
        },
        "totalBytes": {
          "type": "integer"
        },
        "directory": {
          "type": "string"
        }
      },
      "required": [
        "models",
        "totalBytes",
        "directory"
      ],
      "additionalProperties": false
    },
    "resourceRequirements": {
      "ramBytes": 268435456
    },
    "supportedBackends": [],
    "permissions": [],
    "canRunAsync": true,
    "canCancel": true,
    "supportsProgress": false,
    "x-cy-category": "Maintenance",
    "x-cy-tags": []
  }
]
```

## Host project instructions

# Creating and maintaining CyTools_MeshStudio

Mesh Tools must follow Docs/MeshViewer.md: use --desktop --mesh-viewer, open completed
results in the embedded viewport, provide orbit/free mouse-keyboard navigation,
close inspection, scene presets and studio/sun lighting. Static images are insufficient.

Read Docs/SharedInstallation.md. Provide configurable local/shared download storage
and explicit versioned CUDA Toolkit selection. Keep Python private, never move
existing models or accept provider terms implicitly. Expose access-required states
and official links to users and AI clients. Ship without weights and heavy caches.

Read README.md, CyTool.json and tool.py before modifying this tool.
Read Docs/Localization.md. English is the default UI language; French is selectable
and persisted. Options includes language, theme, text scale and component licenses.
Add every new visible string to app/locales/ui.json (en/fr); never translate user data.
Read Docs/GenerationConfigurations.md. Save/load configuration and optional generation
autosave are mandatory. Use explicit configure_generation callbacks; exclude secrets.
For desktop layout these files are inside app/. Read Docs/StandaloneDelivery.md too.
Every user-facing Tool must ship a usable Dear ImGui UI, a Windows .exe and a suitable
Linux launcher. Final root: launcher(s), LISEZ-MOI.md, app/, data/, runtime/ only.
Provide guided model access/download/resume in the UI and staged GitHub updates with
rollback and data preservation. Do not claim a scaffold is a finished application.
Read CyToolsGuide.md (local copy) or CyToolsCore Docs/AgentGuide.md as the implementation contract.
Run `cytools docs` to locate the complete documentation installed with the SDK.

1. Declare every operation in CyTool.json: inputSchema, outputSchema, supportedBackends,
   permissions, resourceRequirements and actual platform support.
2. Register one handler per declared operation in create_runtime().
3. Handler signature: handler(context, parameters) -> JSON-serializable outputs.
4. Check context.cancellation during loops; use context.cancellation.sleep() for waits.
5. Create outputs using context.path('outputs/name.ext'). Never share a fixed output path.
6. Use context.progress(percent, currentStep='...') when supportsProgress is true.
7. Use runtime.register(id, handler, estimate=...) for parameter-dependent RAM/VRAM.
8. Do not implement a second scheduler, job registry, authentication system or MCP parser.
9. No UI, specific AI model or external CLI is required by the core.
10. Treat external files and executable arguments as untrusted; use argv, never shell interpolation.
11. Add real operation tests (invalid inputs, failure, cancellation, output validity).
12. Run: cytools validate CyTool.json; python -m unittest -v; python tool.py describe;
    python tool.py invoke echo --params-file params.json.
13. Document dependencies, model licenses, platform verification and limitations honestly.
14. A descriptor does not implement a backend. Do not claim a capability without code and tests.

User operation parameters cannot choose clientId, owner or a different session.
Permissions belong to the authenticated transport context. Heavy/untrusted runtimes
belong in ProcessWorker; in-process cancellation is cooperative, not forcible.
# Standalone diagnostics and model extensions

Read Docs/StandaloneDiagnosticsAndModels.md. Ship a selectable/copyable application log,
explicit planned/actual video resolution, a local model library and compatible LoRA/device
controls. Save the effective selections in generation recipes. Do not claim unsupported
CPU paths, arbitrary architecture compatibility or generic four-step acceleration.


Lire [Docs/FullOperationAccess.md](Docs/FullOperationAccess.md) : inventaire des capacités natives, parité complète des options métier entre IA et standalone, contrats de sorties composables et preuves de validation. Un formulaire simplifié ne limite pas le contrat du Tool.

Lire Docs/AutomaticInputs.md (AutomaticInputs.md depuis Docs) : chemins absolus acceptés pour les entrées locales, copie automatique privée par job, aucune copie manuelle exigée de l’IA.


## Task-owned files (SDK 0.9.0)

Read Docs/TaskFiles.md (TaskFiles.md from this Docs directory). Configure input roots and all file fields for automatic imports; AI sessions are temporary by default. FinishTask removes imported copies and generated workspaces after workers stop; export wanted results first. Standalone sessions explicitly use temporary=False.

## Operation exclusion groups (SDK 0.10.0)

Read Docs/Scheduler.md. Declare operations[].exclusiveGroups for operations that must
serialize, including conflicting model maintenance. Use the SDK queue and keep RAM/VRAM
estimates; do not add another in-handler queue for the same Runtime. Test independent
operations and hold exclusion until execution/cleanup actually stops on cancellation.
Groups are runtime-local; keep interprocess locks when separate runtimes need them.
Require SDK 0.10.0 or later; older SDKs do not enforce this field.

## Modular CyUI maintenance

Read Docs/CyUIMigration.md before changing the standalone UI. The selected upstream
files in cyui.py and cyui_modules/ are unchanged and pinned/hash-checked by
cyui-source.json. Do not patch them in the application or reintroduce a private
palette/widget implementation. Refresh from the recorded checkout with
scripts/sync_cyui.py. Keep host adapters outside the library and import only used
families. Domain validation, decoding/rendering, jobs, persistence, task ownership
and Undo remain in this application. Preserve documented advanced-editor gaps and
all existing interactions. Run tests/test_modular_ui.py and the relevant native
UI tests; keep the root LICENCES/CyUI-MIT.txt and Options source attribution.


## Native AI communication (Core 0.12.0)

The packaged CyMCPSDK 0.7.1 library implements CLI, JSONL, HTTP and MCP.
Call `ai_communication_status` with `includeOperations: true` for the effective complete
operation schemas, backends, permissions and resources. Use `DescribeOperation`,
`CanRun` and `EstimateResources` before `SubmitJob`; poll `GetJob` or consume `GetEvents`.
MCP provides `op_<operationId>` and the generic `cy_submit_job`; do not flatten or omit
advanced parameters. Absolute readable input paths are imported automatically.
AI sessions are temporary: export wanted results with `cy_export_job` before
`cy_finish_task`; a CLI invocation uses `--export-dir` to retain files.
Never use temporary output paths after task cleanup. Preserve explicit consent for
licences and destructive business actions; discovery does not grant permissions.
Existing application-owned model/provider adapters remain application-owned.
The native communication upgrade does not grant an agent extra filesystem rights.
For the first upgrade from Core 0.10.x use the full Windows package, which includes
the native library. Linux/macOS native builds require validation on those platforms.


## Local MCP access {#local-mcp-access}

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
runtime/python/Scripts/python.exe -m pip install --no-deps app/packages/cytools_core-0.12.0-py3-none-win_amd64.whl
```

Export wanted task files before `cy_finish_task`. Task cleanup preserves original inputs,
installed models, conversations and persistent project documents. Windows x64 is the
validated platform for this update; Linux/macOS native builds require target validation.


# Local MCP access profiles — Core 0.12.0

The native communication library is built from CyMCPSDK commit
`34d4bcae126bc83d1a2925b5047dac36e3d09d92` (or an explicitly selected compatible
committed revision). The default local MCP profile is **Free**. Starting HTTP is
still explicit: importing Core or opening a local Runtime does not start a server.

| Profile ID | Display name | Token | Operation policy |
| --- | --- | --- | --- |
| `free` | Free | None | All registered operations and public job controls |
| `local_controlled` | Local controlled / Local contrôlé | None | Host-selected operation permissions |
| `token_only` | Token only / Jeton seul | Required | All registered operations and public job controls |
| `protected_access` | Protected / Protégé | Required | Credential permissions and host policy |

All four profiles retain argument/output validation, task ownership, resource
budgets, cancellation and the Tool's own business rules. Free uses
`LocalAccessProfile::free`, `LocalHttpServer::UnauthenticatedLoopback` and
`Policy::allow_all()` in CyMCPSDK. Its permission scope is this HTTP host; it does
not modify stored credentials or the permissions of existing CLI/embedded clients.

## Enable the real local service

```powershell
cytool-test --data-dir ./service-data serve --port 8766
```

Connect an MCP client using only `http://127.0.0.1:8766/mcp`. The portable CyTools
JSON endpoint remains `http://127.0.0.1:8766/v1`. Both run in the same native server
and share the same Tool runtime. The address includes the endpoint path.
No account, token or additional transport approval is needed in Free.

```python
from cytools_core.transports.http import HTTPClient
client = HTTPClient('http://127.0.0.1:8766/v1')
print(client.call('DescribeTool'))
```

The native CLI also accepts the URL alone:

```powershell
cytools-native --connect http://127.0.0.1:8766/v1 describe
cytools-native --connect http://127.0.0.1:8766/v1 invoke generate_file --params-file params.json --export-dir C:/Exports/task
```

A native MCP client can use `cymcp::McpClient(url)` with no credential. Existing
stdio MCP and `--connect URL mcp` bridges continue to work. `CYTOOLS_TOKEN` remains
available for token-only/protected services; an empty token omits Authorization.

## Choose or preserve a profile

The host stores `communication.json` inside the selected runtime data directory:

```json
{"schemaVersion": 1, "accessProfile": "protected_access"}
```

A missing/empty/unset `accessProfile` migrates to `free`, preserving other settings.
An explicit supported choice is preserved. Unknown profiles, invalid JSON and
unsupported settings versions fail instead of silently opening the service.
The configuration schema is `cytools_core/schemas/local-access.schema.json`.

CLI selection is explicit and persistent:

```powershell
cytool-test --data-dir ./service-data serve --port 8766 --access-profile protected_access
```

An embedding host may call `make_server(runtime, access_profile='protected_access')`.
For local controlled access, `local_permissions=[...]` supplies its allowed manifest
permissions. Profile changes require restarting the communication host; its
`server.access` metadata reports the active native settings and `server.mcp_url`
the MCP endpoint. The diagnostic operation reports `configuredLocalAccess` separately.

In Protected, provision identities with `create-client --permission NAME` and pass
the issued credential through the private environment/vault. Only Token only
expands a verified credential's operation scope, and only within that server;
the persisted credential and other hosts remain unchanged.

## Identity and task lifetime

The server always binds **127.0.0.1**, retaining Host/Origin checks and request
bounds. Free and Local controlled share one transport-issued local principal per
running HTTP host. They do not provide per-caller token identity isolation.
Protected and Token only derive the principal from the verified credential.
Business `clientId`, `principal` or `owner` fields never choose that identity.

MCP HTTP calls span multiple POSTs. Stateless calls use a stable scope for the
transport principal; legacy MCP sessions keep their transport-issued session scope. Export wanted files before `cy_finish_task`; finish explicitly
on stateless HTTP clients. Stopping the host cleans its owned MCP tasks after
requests/workers stop. A disconnected stateless HTTP client is not an immediate
cleanup signal; temporary-session expiry remains available. Stdio bridge disconnect
cleanup and the existing reservation lifetime rules are unchanged.

## Local verification

Run `.venv/Scripts/python -m pytest -q`. Coverage includes the real reference Tool's
read/write handler over tokenless HTTP and MCP HTTP, all four profiles, argument
validation, protected isolation, persisted profile migration, native URL-only CLI,
exports and task cleanup. AIChat's existing chat tests and a Free HTTP chat turn were
also exercised locally with fixture providers, without external inference.
Windows x64 is verified here; other native platforms require their own validation.

## Shared model catalogue

Call `model_hub_sync_status` for startup registration results, `model_hub_sync` to refresh and `model_hub_check` to check compatibility. When reusing a model, consume its returned local path. Use `cy_describe_operation` for effective schemas and permissions.

## MCP discovery

Code Mode and the on-demand documentation index are enabled with CyToolsCore 0.15.1. Use `cy_tools_search` with `view: "documentation"`, `cy_resources_read` for the agent guide, and `cy_tools_execute` to chain operations. Use `--mcp-catalog direct` for clients using the previous tool names.
