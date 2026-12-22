# VCMI-Mod · The Subspace (亚空间 9.2 · 星垒) & HoMM3 Mod Pipeline Skill

A custom **Heroes of Might and Magic III (VCMI 1.7.5+)** town faction mod (**The Subspace — Sanctum of Radiant Sins**, v9.2.0) paired with a reusable AI Agent Skill (`homm3-vcmi-mod-pipeline`) for designing, modeling, rendering, verifying, and shipping HoMM3/VCMI mods end-to-end.

---

## Preview / 城防实景预览

### 3-State Siege Overview (Intact / Drawbridge Open & Damaged / Breached & Tower Ruined)
![Siege 3-State Overview](./docs/fort9.png)

### Gatehouse & Curved Spandrel Close-Ups
| Intact Gatehouse | Open Drawbridge & Damaged Wall |
| :---: | :---: |
| ![Intact Gatehouse](./docs/a.png) | ![Open Drawbridge](./docs/a2.png) |

---

## Repository Structure / 目录结构

- `Mods/vcmi_subspace_mod/` — Complete VCMI 1.7.5+ Town Mod (`v9.2.0`): 14 units (`u00`–`u13`), heroes, town & 32×`1x/2x` Blender Cycles OPTIX siege sprites, and SIL OFL 1.1 Noto Sans SC font (`AstralSC.ttf` + `OFL.txt`).
- `Maps/` — Standalone verification maps:
  - `SiegeLab.vmap` — Fast siege lab (Expert Ballistics + shooters vs fast melee defenders) for testing towers, drawbridge, and wall breaches.
  - `SubspaceTrial.vmap` — Dual-town trial map for full town screen, recruitment, and field combat checks.
- `skills/homm3-vcmi-mod-pipeline/` — Reusable Antigravity / AI Agent Skill (`SKILL.md` + `references/`) covering the 5-stage HoMM3/VCMI mod workflow.
- `scripts/` — Procedural Blender (`bpy` + Cycles OPTIX) siege generator (`keep.py`), `1x/2x` sprite compositor (`join.py`), orthographic Cycles stage (`cycles_render.py`), and automated verification packager (`pack9.py`).

---

## Installation (VCMI 1.7.5+) / 安装方法

1. Make sure you have **VCMI 1.7.5+** and your own legal copy of **Heroes of Might and Magic III** data installed.
2. Exit VCMI. Back up any previous `Mods/vcmi_subspace_mod` outside the `Mods/` folder.
3. Copy `Mods/vcmi_subspace_mod` into your VCMI user data `Mods/` directory, and copy `Maps/*.vmap` into your VCMI user data `Maps/` directory.
4. Enable **The Subspace - Sanctum of Radiant Sins** in VCMI Launcher and start a new game on `SiegeLab.vmap` or `SubspaceTrial.vmap`.

---

## Using the Agent Skill / 使用通用 Mod 制作技能

Copy `skills/homm3-vcmi-mod-pipeline/` into your local agent skills directory (e.g. `~/.gemini/config/skills/homm3-vcmi-mod-pipeline/` or your project's `.agents/skills/`).

---

## License & Compliance / 许可与声明

- Original mod configs, procedural scripts, and rendered assets in this repository are original works for VCMI.
- `Mods/vcmi_subspace_mod/content/data/AstralSC.ttf` is **Noto Sans SC Thin**, redistributed under the **SIL Open Font License 1.1** (see `OFL.txt`).
- This repository contains **zero** copyrighted base HoMM3 `.lod`/`.snd`/`.vid` files or VCMI binaries.
