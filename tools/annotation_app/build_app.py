"""Rebuild the offline app from bundled public crops; no external paths or dependencies.

Run: python tools/annotation_app/build_app.py
Does not read human labels, private keys, predictions or model checkpoints.
"""
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
sha=lambda data:hashlib.sha256(data).hexdigest()
source=json.loads((HERE/'SOURCE_PACKAGE.json').read_text(encoding='utf-8'))
manifest=(HERE/'goi_198_crop/items.json').read_bytes()
assert sha(manifest)==source['manifest_sha256'], 'Manifest changed'
items=json.loads(manifest)
assert len(items)==198 and sum(it['agreement_subset'] for it in items)==40
hashes=[]
for item in items:
    for kind in ['crop','zoom','full']:
        relative=item[kind]
        path=(HERE/'goi_198_crop'/relative).resolve()
        assert path.is_relative_to((HERE/'goi_198_crop').resolve())
        hashes.append(relative+':'+sha(path.read_bytes()))
assert hashes==source['image_sha256'], 'Original image bytes changed'
fingerprint=sha((sha(manifest)+'\n'+'\n'.join(hashes)).encode())
assert fingerprint==source['package_fingerprint'], 'Package fingerprint changed'
bundled={'items':items,'fingerprint':fingerprint,'manifest_sha256':sha(manifest)}
template=(HERE/'view.template.html.in').read_text(encoding='utf-8')
css=(HERE/'style.css').read_text(encoding='utf-8')+'\n'+(HERE/'ui.css').read_text(encoding='utf-8')
app=template.replace('/*__CSS__*/',css)
app=app.replace('/*__BUNDLE__*/','const BUNDLED='+json.dumps(bundled,ensure_ascii=False).replace('<','\\u003c')+';')
app=app.replace('/*__JS__*/',(HERE/'app.js').read_text(encoding='utf-8'))
assert all(marker not in app for marker in ['/*__CSS__*/','/*__BUNDLE__*/','/*__JS__*/'])
(HERE/'MO_APP_GAN_NHAN.html').write_text(app,encoding='utf-8',newline='\n')
print('Built app: verified 198 crops / 594 unchanged images / fixed 40 subset. No labels read.')
