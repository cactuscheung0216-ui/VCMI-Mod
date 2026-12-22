from diag8 import *
import zipfile
lab=Path('../lab900/user')
out=Path('../Subspace-9.0.0.zip')
entries={'Mods/'+p.relative_to('work').as_posix():p for p in base.parent.rglob('*') if p.is_file()}
entries['Maps/SubspaceTrial.vmap']=Path('SubspaceTrial.vmap')
entries['Maps/SiegeLab.vmap']=Path('SiegeLab.vmap')
assert len(list(S.glob('AX*.png')))==len(list(H.glob('AX*.png')))==32
for p in S.glob('AX*.png'):
 assert tuple(v*2 for v in Image.open(p).size)==Image.open(H/p.name).size
for n in range(14):
 for seq in json.loads((S/('u%02d.json'%n)).read_text())['sequences']:
  for fn in seq['frames']:
   assert all((p/fn).is_file() for p in [S,H]),fn
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for k,p in entries.items():
  assert (lab/k).read_bytes()==p.read_bytes(),k
  z.write(p,k)
 z.write('README9.txt')
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(len(entries),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())


