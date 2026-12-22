# VCMI Sandbox Isolation & Release Packaging Gate

Standardized verification and packaging protocol before shipping any VCMI 1.7.5+ mod `.zip`.

## 1. Sandbox Isolation Layout
Keep each major milestone isolated so regressions can be compared side-by-side:
```text
<PROJECT_ROOT>/
  v<N>/
    work/<mod_id>/          # Authoritative mod build tree
    keep.py / join.py       # Procedural Blender + Pillow generators
    fort.png / movement.gif # Visual sign-off sheets
    SubspaceTrial.vmap      # Full town + field test map
    SiegeLab.vmap           # Fast siege verification map
  lab<N>/
    bin/VCMI_client.exe     # Symlinked or local VCMI runtime
    user/Mods/<mod_id>/     # Synced mirror of v<N>/work/<mod_id>
    user/Maps/              # Synced test maps
    user/logs/              # VCMI_Client_log.txt for diagnostics
```

## 2. Mandatory Pre-Release Verification Script
Run via `<PY_BPY>` (or any Python with `Pillow`) before handing off a release `.zip`:

```python
from pathlib import Path
from PIL import Image
import json, zipfile, hashlib

def package_and_verify(work_mod: Path, lab_user: Path, maps: list[Path], out_zip: Path, prefix: str, readme_text: str):
    S = work_mod / 'content/sprites' / work_mod.name
    H = work_mod / 'content/sprites2x' / work_mod.name

    # 1. Siege 32-sprite 1x/2x parity
    s_siege = sorted(S.glob(f'{prefix}*.png'))
    h_siege = sorted(H.glob(f'{prefix}*.png'))
    assert len(s_siege) == len(h_siege) == 32, f'Expected 32 siege sprites, got {len(s_siege)}/{len(h_siege)}'
    for p in s_siege:
        assert tuple(v * 2 for v in Image.open(p).size) == Image.open(H / p.name).size, f'2x mismatch: {p.name}'

    # 2. Creature frame completeness (u00..u13)
    for n in range(14):
        seq_file = S / f'u{n:02d}.json'
        if seq_file.is_file():
            for seq in json.loads(seq_file.read_text('utf-8-sig'))['sequences']:
                for fn in seq['frames']:
                    assert (S / fn).is_file() and (H / fn).is_file(), f'Missing frame: {fn}'

    # 3. Build archive & enforce byte-for-byte parity with tested lab sandbox
    entries = {f'Mods/{work_mod.name}/' + p.relative_to(work_mod).as_posix(): p for p in work_mod.rglob('*') if p.is_file()}
    for mp in maps:
        entries[f'Maps/{mp.name}'] = mp

    with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED, compresslevel=2) as z:
        for arcname, src in sorted(entries.items()):
            assert (lab_user / arcname).read_bytes() == src.read_bytes(), f'Sandbox drift: {arcname}'
            z.write(src, arcname)
        z.writestr('README.txt', readme_text.encode('utf-8'))

    # 4. Archive integrity & digest
    with zipfile.ZipFile(out_zip) as z:
        assert z.testzip() is None, 'Corrupt zip entry detected'
        count = len(z.namelist())
    sha = hashlib.sha256(out_zip.read_bytes()).hexdigest()
    return count, out_zip.stat().st_size, sha
```

## 3. Public GitHub Sharing Checklist (OpSec & Copyright)
- **Safe to publish**: The `SKILL.md` + `references/`, Python/Blender generator scripts, JSON configs, original artwork/3D renders, `.vmap` test maps, and `README`.
- **Never commit to GitHub**:
  - Base HoMM3 proprietary files (`.lod`, `.snd`, `.vid`, original sprites/audio extracted from `E:\HoMM 3`).
  - VCMI client binaries (`lab*/bin/`), local user logs (`VCMI_Client_log.txt`), or absolute local paths / personal usernames / proxy settings.
  - Large binary `.zip` archives in git history — attach release `.zip`s via **GitHub Releases** instead of committing them to the repo tree.
