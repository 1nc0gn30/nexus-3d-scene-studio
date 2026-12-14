<div align="center">

# Nexus 3D Scene Studio

Pure-Python parametric 3D geometry studio: procedural meshes, SDF isosurface polygonization, multi-format export, local REST server, and Model Context Protocol server, with zero runtime dependencies.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-%3E%3D3.8-3776AB?style=flat-square)](pyproject.toml)
[![Version 2.6.0](https://img.shields.io/badge/Version-2.6.0-1a73e8?style=flat-square)](package.json)
[![MCP 2024-11-05](https://img.shields.io/badge/MCP-2024--11--05-555?style=flat-square)](docs/MCP_GUIDE.md)

<img src="assets/hero-banner.svg" alt="Nexus 3D Scene Studio banner" width="100%" />

| Geometry sources | Export formats | MCP tools | Runtime dependencies |
| :---: | :---: | :---: | :---: |
| 7 shape families + SDF presets | 6 formats + ZIP bundle | 12 over stdio | 0 (stdlib only) |

</div>

## What It Does

Nexus 3D Scene Studio generates deterministic 3D meshes from code and serves them through a local web workstation, a REST API, and a 12-tool Model Context Protocol server. The engine is pure Python standard library under `src/nexus_3d_scene_studio/`; the workstation is a Three.js WebGL page at `public/index.html` (styling follows Google Material 3 tokens).

- **Parametric and 4D geometry** (`geometry_engine.py`): 4D stereographic hypercube (`tesseract`), `(p, q)` torus knots, deformed superquadrics (`pinch`, `taper`, `bend`, `twist`), Platonic solids, C60 Fullerene buckyballs, Mobius strips, Fibonacci sphere lattices, multi-octave heightmap terrains.
- **Fractals and attractors** (`procedural_fractals.py`): Lorenz, Rossler, Aizawa, and Chen strange-attractor tube ribbons, Klein bottles, Menger sponges, multi-tier LOD decimation pyramids.
- **Volumetric SDF and CSG meshing** (`sdf_isosurface.py`): watertight Marching Tetrahedra polygonization of Triply Periodic Minimal Surfaces (`gyroid`, `schwarz_p`, `neovius`), Mandelbulb fractals, metaballs, smooth and hard CSG boolean primitives.
- **Export and budget auditing** (`mesh_exporter.py`, `scene_optimizer.py`): Wavefront `.obj` + `.mtl`, ASCII `.stl`, ASCII `.ply`, embedded-buffer `.gltf` 2.0, Three.js `BufferGeometry` JSON, standalone OrbitControls WebGL `.html`, complete `.zip` bundles (`model.obj`, `material.mtl`, `model.stl`, `model.gltf`, `model.ply`, `model.json`, `viewer.html`, `audit.json`, `README.md`), polygon and VRAM budget grading.

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/nexus-3d-scene-studio.git
cd nexus-3d-scene-studio
python3 -m pip install -e ".[dev]"
python3 server.py --port 8082
curl -s http://127.0.0.1:8082/health
```

The workstation and REST API listen on `http://127.0.0.1:8082` by default (`--host` defaults to `127.0.0.1`; local-origin CORS covers `localhost`, `127.0.0.1`, `::1`). Alternates from disk: `nexus-3d serve --host 127.0.0.1 --port 8082`, `node bin/nexus-3d.js web`, `make serve`.

- **Version**: `2.6.0` (per `package.json`, `src/nexus_3d_scene_studio/__init__.py`, `mcp_server.py`)
- **Default endpoint**: `http://127.0.0.1:8082`
- **Dossier**: [Zoth Studio v2 entry](https://zoth.nullai.tech/tools/nexus-3d-scene-studio)

## Architecture

```mermaid
flowchart LR
    CLI["nexus-3d / scene-studio<br/>node bin/nexus-3d.js"] --> ENG["geometry_engine<br/>procedural_fractals<br/>sdf_isosurface"]
    ENG --> EXP["mesh_exporter<br/>obj stl ply gltf json html zip"]
    ENG --> AUD["scene_optimizer<br/>budget + VRAM audit"]
    ENG --> SRV["ui_server :8082<br/>REST + static host"]
    ENG --> MCP["mcp_server stdio<br/>JSON-RPC 2.0 2024-11-05"]
    SRV --> WEB["public/index.html<br/>Three.js workstation"]
```

## CLI and API

Both `nexus-3d` (`scene-studio`) and `node bin/nexus-3d.js` expose the same surface (`src/nexus_3d_scene_studio/cli.py`: `generate`, `audit`, `mcp`, `serve`, `platform`, `test`; flags `--help`, `--version`, `--status`, `--json`, `--test`).

| Command | Purpose | Example |
| :--- | :--- | :--- |
| `generate` | Write a procedural mesh (`-f obj\|stl\|json\|html\|gltf\|ply`, `--theme dark\|light`) | `nexus-3d generate torus_knot -p "p=3,q=5" -f obj -o knot.obj` |
| `generate` | JSON params form | `nexus-3d generate tesseract -p '{"size":2.0,"angle_4d":0.6}' -f gltf -o hypercube.gltf` |
| `generate` | Themed standalone viewer | `nexus-3d generate buckyball -f html --theme dark -o viewer.html` |
| `audit` | Grade polygon budget, area, bounding box, VRAM (`--json`) | `nexus-3d audit torus_knot -p "p=3,q=7" --json` |
| `audit` | Audit a file on disk | `nexus-3d audit knot.obj --json` |
| `mcp` | List tools / emit client config (`--tools`, `--config claude\|cursor\|cline\|zed\|generic`) | `nexus-3d mcp --tools` |
| `serve` | Start workstation + REST (`--host 127.0.0.1 --port 8082 --open`) | `nexus-3d serve --host 127.0.0.1 --port 8082` |
| `platform` | Runtime and graphics diagnostics (`--json`) | `nexus-3d platform --json` |
| `test` | Run internal suite | `nexus-3d test` |

REST endpoints on `127.0.0.1:8082` (from `src/nexus_3d_scene_studio/ui_server.py`):

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/health`, `/api/health` | Service status, version, uptime, platform summary |
| `GET` | `/api/presets` | Procedural shape presets and parameter schemas |
| `GET` | `/api/sdf/presets` | Volumetric SDF and TPMS presets |
| `GET` | `/api/mcp/config?client=claude\|cursor\|cline\|zed\|generic` | MCP client configuration snippet |
| `GET` | `/api/diagnostics` | System and Python runtime diagnostics |
| `POST` | `/api/generate` | Generate a mesh; returns Three.js JSON plus budget audit |
| `POST` | `/api/sdf/generate` | Polygonize an SDF/TPMS preset via Marching Tetrahedra |
| `POST` | `/api/export` | Export mesh to `obj`, `stl`, `json`, `html`, `gltf`, or `ply` |
| `POST` | `/api/audit` | Audit raw mesh data or a named procedural shape |
| `POST` | `/api/export-zip` | ZIP bundle (`OBJ`, `MTL`, `STL`, `glTF`, `PLY`, `JSON`, `HTML`, `audit.json`) |

### MCP server (`stdio`)

JSON-RPC 2.0 over stdio, `protocolVersion: 2024-11-05`. Start with `nexus-3d mcp` (or `make mcp`). Registered tools (12), schemas in [docs/MCP_GUIDE.md](docs/MCP_GUIDE.md):

- `nexus_generate_tesseract`, `nexus_generate_torus_knot`, `nexus_generate_superquadric`, `nexus_generate_solid`, `nexus_generate_terrain`
- `nexus_generate_fractal`, `nexus_generate_lod_pyramid`, `nexus_generate_sdf_isosurface`, `nexus_evaluate_csg_boolean`
- `nexus_export_mesh`, `nexus_audit_mesh`, `nexus_get_diagnostics`

On ZothOS v3.4.0 workstations, `nexus-3d` is on the system `PATH` and pairs with the [Zoth Studio v2 dossier](https://zoth.nullai.tech/tools/nexus-3d-scene-studio) on loopback `127.0.0.1:8082`.

<details>
<summary>Repository tree</summary>

```text
nexus-3d-scene-studio/
├── assets/hero-banner.svg                  # Studio vector banner
├── bin/nexus-3d.js                         # Unified CLI, web, and Electron launcher
├── bin/nexus-3d-scene-studio-tui           # Braille TUI and benchmark harness (--json, --benchmark)
├── docs/                                   # Math, export format, and MCP specifications
├── public/index.html                       # Interactive Three.js WebGL workstation
├── server.py                               # Launcher (defaults: --host 127.0.0.1 --port 8082)
├── src/nexus_3d_scene_studio/
│   ├── geometry_engine.py                  # Parametric 3D/4D manifold generators
│   ├── procedural_fractals.py              # Strange attractors, Klein bottle, Menger, and LOD
│   ├── sdf_isosurface.py                   # Marching Tetrahedra SDF, TPMS, and CSG booleans
│   ├── mesh_exporter.py                    # OBJ, MTL, STL, PLY, glTF 2.0, Three.js, and HTML
│   ├── scene_optimizer.py                  # Polygon budget, VRAM, and bounding-box auditor
│   ├── ui_server.py                        # ThreadingHTTPServer REST API and static host (:8082)
│   ├── mcp_server.py                       # JSON-RPC 2.0 stdio MCP server (2024-11-05, 12 tools)
│   └── cli.py                              # Subcommand CLI (nexus-3d / scene-studio)
├── examples/                               # Gallery scripts, sample OBJ/STL, viewers, MCP configs
└── tests/                                  # Pytest geometry, SDF, glTF/PLY, CLI, MCP, and HTTP suite
```

</details>

## Testing and Verification

```bash
python3 -m pytest -q
node bin/nexus-3d.js --status --json
gitleaks detect --source . --no-banner --redact
```

`Makefile` targets: `make install`, `make test`, `make test-mcp`, `make test-cli`, `make test-ui`, `make serve`, `make mcp`. `package.json` scripts: `npm run web`, `npm run cli`, `npm test`, `npm run test:ui`. Sample models, standalone viewers, and MCP client presets under `examples/` are covered by `tests/test_examples.py`.

## Support

Nexus 3D Scene Studio is 100% free and open-source with zero paywalls:

- **Buy Us a Coffee (Stripe)**: [https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X)
- **Solana Tip Address**: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK` (`solana:GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`)

## License

Released under the [MIT License](LICENSE). Engineered by **Neal Frazier Tech** ([@1nc0gn30](https://github.com/1nc0gn30) • [https://github.com/1nc0gn30/nexus-3d-scene-studio](https://github.com/1nc0gn30/nexus-3d-scene-studio)) • **NullAI Platform** ([https://nullai.tech](https://nullai.tech)).
