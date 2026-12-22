# Siege Geometry & 32-Sprite Blueprint (VCMI 1.7.5)

Reusable architectural rules for building HoMM3 siege screens in Blender (`bpy` + Cycles OPTIX) and compositing into VCMI's 32-sprite siege format.

## 1. The 32 Siege Sprites Contract
Every town siege requires 32 PNGs in both `sprites/<faction>/` (`1x`, canvas `800×556`) and `sprites2x/<faction>/` (`2x`, canvas `1600×1112`), using a 2-letter faction prefix `<PF>` (e.g. `AX`):
- **Backdrop & Moat**: `<PF>BACK`, `<PF>TPWL` (rear curtain), `<PF>MOAT`, `<PF>MLIP` (moat bank)
- **Static Wall Segments**: `<PF>WA2` (bottom static), `<PF>WA5` (top static)
- **Destructible Walls (3 states: 1=intact, 2=damaged, 3=breached)**:
  - `<PF>WA11..13` (bottom), `<PF>WA31..33` (bottomMid), `<PF>WA41..43` (upperMid), `<PF>WA61..63` (upper)
- **Gatehouse & Drawbridge**:
  - `<PF>ARCH` (permanent gatehouse arch, remains standing when gate is destroyed)
  - `<PF>DRW1`, `<PF>DRW2` (open + lowered drawbridge), `<PF>DRW3` (destroyed), `<PF>DRWC` (closed/transition)
- **Three Archer Towers (`TW2`=top, `MAN`=keep, `TW1`=bottom)**:
  - `<PF>TW21`, `<PF>TW22` (ruined), `<PF>TW2C` (front battlement overlay)
  - `<PF>MAN1`, `<PF>MAN2`, `<PF>MANC`
  - `<PF>TW11`, `<PF>TW12`, `<PF>TW1C`

## 2. Seamless Gatehouse-to-Wall Coupling ($C^1$ Spine)
Never approximate a curved gatehouse shoulder with an independent rigid rotation; it causes horizontal kinks and walkway height steps against `WA3` and `WA4`.
1. Define a single parametric curtain spine `X(t), Y(t)` (`Y(t) = -t / 0.395`) shared by all `WA1`–`WA6` wall segments.
2. Across the gatehouse span `t in [t_top, t_bot]` (e.g. `[277, 360]`):
   - Use a **3-piece $C^1$ Hermite spline `GX(t)`**:
     - Upper spandrel `[t_top, t_a]`: Hermite matching `(X(t_top), X'(t_top))` to `(X_a, m_portal)`.
     - Central portal `[t_a, t_b]`: linear slope `m_portal ≈ 0.65–0.72` so the archway faces **~3/4 toward the camera** (avoiding edge-on foreshortening under `az=0` orthographic projection).
     - Lower spandrel `[t_b, t_bot]`: Hermite matching `(X_b, m_portal)` to `(X(t_bot), X'(t_bot))`.
   - Define `crown(t) = z_wall + dz_arch * cos(pi * (t - t_mid) / (t_bot - t_top))**2` so walkway height, parapet bands, and merlons match `WA4` and `WA3` with **0 px step** at both endpoints.
   - Place solid abutment pilasters at `t_top` and `t_bot` so breached `WA43`/`WA33` leave clean structural piers.

## 3. Holdout Cutout, Drawbridge & Tower Rules
- **Exact Archway Cutout**: Render `ARCH` with the `DOOR` mesh temporarily enabled and `DOOR.is_holdout = True` so Cycles punches an exact anti-aliased portal opening without manual masks.
- **Drawbridge Alignment**:
  - Build `DOOR`, `DRW2`, and `DRW3` directly on `GX(t)` (recessed slightly behind the outer voussoirs).
  - Tuck the drawbridge's right curbs flush to `GX(t_edge) - offset` on both upper and lower edges so no triangular gap appears against the 3/4-angled jambs.
  - Use high-density suspension chain links (`>= 24` links for intact, `~8–10` snapped stubs for destroyed) so chains read as continuous taut metal rather than dotted artifacts.
- **Towers & Rear Wall Hygiene**:
  - Keep `creature` archer anchors (`x - 253, y - 235` relative to tower platform center) unobstructed by front battlements (`*C`).
  - Add flared machicolation corbels, recessed lit arrow-slits, and stepped plinths so towers match the gatehouse silhouette.
  - **Destruction Audit**: Always inspect the ruined top-tower state (`TW22`) in the 3-state composite sheet to confirm `REAR` (`TPWL`) has no orphan pillars poking out behind the rubble.
- **Projection Shadows**: Composite soft contact shadows onto `BACK` with tightly bounded radii so gatehouse shadows never bleed dark blobs onto the moat.
