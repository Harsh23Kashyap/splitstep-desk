"""Build a checked index and six lazily loaded variance-group shards."""
from pathlib import Path
import hashlib,json,shutil

ROOT=Path(__file__).resolve().parent
W=ROOT/'website';(W/'data').mkdir(parents=True,exist_ok=True)
inputs=json.loads((ROOT/'inputs/cohort.json').read_text())
results=json.loads((ROOT/'results/study.json').read_text())
def encode(obj):return (json.dumps(obj,separators=(',',':'),allow_nan=False)+'\n').encode()
def sha(data):return hashlib.sha256(data).hexdigest()
groups={}
for variance in range(1,7):
    cases=[dict(config=c,result=r) for c,r in zip(inputs['configurations'],results['records']) if c['variance_id']==variance]
    assert len(cases)==768
    payload=encode(dict(schema='splitstep-cases-v1',variance_id=variance,cases=cases))
    path=f'data/variance-{variance}.json';(W/path).write_bytes(payload)
    groups[str(variance)]=dict(path=path,sha256=sha(payload),bytes=len(payload),cases=len(cases))
rows=[]
for c,r in zip(inputs['configurations'],results['records']):
    receipts=r['receipts']
    rows.append(dict(id=c['id'],variance_id=c['variance_id'],rotation_id=c['rotation_id'],
        geometry=c['name'],lambda_squared=c['lambda_squared'],step=c['step'],steps=c['steps'],
        verdict=r['symmetric_error_verdict'],baseline_error=receipts[0]['normalized_error'],
        symmetric_error=receipts[2]['normalized_error'],euler_contractive=receipts[3]['strictly_contractive'],
        baseline_false_small=receipts[0]['false_small_proxy'],symmetric_false_small=receipts[2]['false_small_proxy'],
        exact_false_small=receipts[4]['false_small_proxy']))
index=encode(dict(schema='splitstep-index-v1',groups=groups,rows=rows,summary=results['summary'],
    seal=results['seal'],study_file_sha256=sha((ROOT/'results/study.json').read_bytes()),
    validation=json.loads((ROOT/'results/independent-check.json').read_text()),
    controls=json.loads((ROOT/'results/controls.json').read_text())))
(W/'data/index.json').write_bytes(index)
js=(ROOT/'src/app.js').read_text().replace('/*__NUMERICS__*/',(ROOT/'src/numerics.mjs').read_text().replace('export ','')).replace('__INDEX_SHA__',sha(index))
name='app.'+sha(js.encode())[:16]+'.js'
for old in W.glob('app.*.js'):old.unlink()
(W/name).write_text(js)
(W/'index.html').write_text((ROOT/'src/index.html').read_text().replace('__APP__',name))
shutil.copy2(ROOT/'src/style.css',W/'style.css');shutil.copy2(ROOT/'NOTICE.md',W/'NOTICE.md')
(W/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found — Splitstep Desk</title><h1>This step has no page.</h1><p><a href="/splitstep-desk/">Return to Splitstep Desk</a></p></html>\n')
print(json.dumps(dict(script=name,index_bytes=len(index),index_sha256=sha(index),groups=groups),indent=2))
