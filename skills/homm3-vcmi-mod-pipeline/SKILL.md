---
name: homm3-vcmi-mod-pipeline
description: >-
  End-to-end industrial pipeline for designing, modeling, rendering, verifying,
  and packaging Heroes of Might and Magic III (VCMI 1.7.5+) town/faction mods
  using JSON schemas, local ComfyUI 3-view generation, Blender Cycles (bpy/OPTIX)
  unit & siege pipelines, isolated VCMI sandboxes, and automated release gates.
  Activate whenever creating, redesigning, debugging, or shipping a HoMM3 / VCMI
  faction, creature, hero, town screen, or siege fortification mod.
---

# HoMM3 / VCMI 1.7.5 Mod Design-to-Delivery Pipeline

Production-proven, repeatable workflow for taking a Heroes of Might and Magic III (VCMI 1.7.5+) custom faction or content mod from design doc to verified release `.zip`, using local GPU rendering (`bpy` Cycles OPTIX + ComfyUI) and isolated VCMI sandboxes.

---

## 1. Core Engineering Guardrails

1. **Never Pollute the Base Game**: Always run VCMI against an isolated sandbox directory (`<LAB_DIR>/user/`) with separate `Mods/` and `Maps/`. Never modify the user's base HoMM3 data files directly.
2. **Environment Isolation**: Keep Blender's embedded/venv Python (`<PY_BPY>`, e.g. Python 3.11 + `bpy 4.5+` + Pillow + NumPy) separate from ComfyUI's Python (`<PY_COMFY>`) and system Python.
3. **Visual Gate Before Packaging**: Never bump version numbers or ship a `.zip` before inspecting composite review sheets (creature animation GIFs/sheets, 3-state siege overview `fort.png`, and gatehouse close-ups) AND verifying live in VCMI.
4. **Strict `1x` / `2x` Parity**: Every sprite in `content/sprites/<faction>/` MUST have an exact `2x` counterpart in `content/sprites2x/<faction>/` with `(w*2, h*2)` dimensions.
5. **Clean IP & Licensing**: Use only original faction/character designs, open-source commercial-safe fonts (e.g. Noto Sans CJK / Source Han Sans), and clean original/licensed audio. Never bundle copyrighted base HoMM3 `.lod`/`.snd`/`.vid` assets in public repos.

---

## 2. Five-Stage Production Workflow

### Stage 1: Design & VCMI JSON Contract
- Lock faction identity: 7 base + 7 upgraded creatures (`u00`–`u13`), hero roster (`h00`–`h07`), town buildings, color palette, and architectural language.
- Author validated JSON under `work/<mod_id>/`:
  - `mod.json` (`compatibility.min: "1.7.5"`, `modType: "Town"`)
  - `content/config/factions.json` (town screen, siege coordinates, creatures, buildings)
  - `content/config/creatures_low.json`, `creatures_high.json`, `heroes.json`
- **VCMI 1.7.5 Engine Boundary Check** (assess before promising mechanics):
  - **Native JSON + Bonus System (Safe)**: Custom stats, resistances, spells, shooters/flyers, standard growth/dwellings, town screen, siege towers/moat/walls, hero specialties using standard VCMI bonus types.
  - **Restricted / Engine-Limited**: Complex custom pre-battle scripts, bespoke economy/resource-stealing triggers, custom altar conversion rules, or third-party mod building ID collisions (e.g. HotA building ID `24`). Document workarounds or cut early.

### Stage 2: Concept Art & ComfyUI 3-View Sheets
- Lock hero/creature concept art first (`art_raw/`).
- Generate orthographic front/side/back 3-view turnarounds via local ComfyUI (`ReferenceLatent` / Img2Img workflow) at consistent resolution.
- Run automated Pillow integrity checks and manual silhouette review before 3D modeling.

### Stage 3: Blender (`bpy` Cycles OPTIX) Asset Pipeline
- **Units & Heroes**:
  - Build rigged meshes with Blender Armature + vertex groups + calibrated HoMM3 orthographic camera (`az`, `el`, `ortho_scale`).
  - Render full combat animation groups (standing, walk/fly start-loop-end, attack up/straight/down, defend, hit, death) to `1x` and `2x` PNGs.
  - Export an animated review GIF (`movement.gif`) and side-by-side contact sheet for visual sign-off.
- **Siege Fortifications (Walls, Gatehouse, Drawbridge, Towers)**:
  - Follow the parameterized blueprint in [siege_geometry_and_sprites.md](./references/siege_geometry_and_sprites.md):
    - Drive wall segments (`WA1`–`WA6`) from a continuous spine `X(t), Y(t)` and bind the gatehouse (`ARCH`) via a $C^1$ Hermite spline `GX(t)` so walkway height and parapets join with **0 px step** while keeping the portal angled ~3/4 toward the camera.
    - Use `DOOR` with `is_holdout = True` while rendering `ARCH` for exact archway cutouts.
    - Render all 32 siege sprites (`1x` + `2x`), composite a 3-state review sheet (intact / open-damaged / breached-ruined) + gatehouse close-ups, and verify zero orphan pillars or shadow leaks.

### Stage 4: Isolated VCMI Sandbox Verification
- Sync `work/<mod_id>/` into `<LAB_DIR>/user/Mods/<mod_id>/`.
- Include dedicated test maps in `<LAB_DIR>/user/Maps/`:
  - A **Siege Lab map** (`SiegeLab.vmap`: attacker with Expert Ballistics + shooters vs fast melee defenders) to test tower destruction, drawbridge lowering, gate/wall breaching, and pathfinding in < 2 minutes.
  - A **Trial map** (`Trial.vmap`) for full town screen, recruitment, and field combat checks.
- Launch VCMI via a minimal `.cmd` (`set SDL_RENDER_DRIVER=software` if needed on headless/remote sessions) and inspect `VCMI_Client_log.txt` for missing frames or JSON warnings.

### Stage 5: Automated Release Gate & Packaging
- Follow [release_gate_and_packaging.md](./references/release_gate_and_packaging.md) to run mandatory assertions (`32×1x/2x` siege parity, all creature frame checks, byte-for-byte parity with `<LAB_DIR>/user/`, `zipfile.testzip() is None`, SHA-256) before producing `<ModName>-<version>.zip`.
