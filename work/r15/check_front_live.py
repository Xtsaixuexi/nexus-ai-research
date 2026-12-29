"""Run from the workspace root with python -B -X utf8 work/r15/check_front_live.py."""
from pathlib import Path
import argparse
import json
import math
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit, unquote, urldefrag
from urllib.request import Request, build_opener, ProxyHandler

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument('--stage', type=Path, default=HERE / 'stage')
ap.add_argument('--cache', type=Path, default=HERE.parent / 'b9')
args = ap.parse_args()
stage = args.stage.resolve()
cache = args.cache.resolve()
front = json.loads((stage / 'radar/front_bge.json').read_text(encoding='utf8'))
assert len(front['rows']) == 301
sys.path.insert(0, str(stage/'radar'))
import refresh
from collections import Counter
snapshot = refresh.prior(refresh.OUT)
refs = json.loads((stage / 'radar/front_library.json').read_text(encoding='utf8'))['refs']
assert len(refs) == 18
expected = front['rows'] + snapshot['items'] + refs
print('expected fixed, snapshot, references, total',len(front['rows']),len(snapshot['items']),len(refs),len(expected),flush=True)
opener = build_opener(ProxyHandler({}))
def visit(req, expected=200):
    try:
        with opener.open(req, timeout=900) as response:
            assert response.status == expected, response.status
            return response.read()
    except HTTPError as e:
        if e.code != expected:
            raise AssertionError((e.code, e.read()[:260])) from e
        e.close()

run = subprocess.Popen(
    [sys.executable, '-B', '-X', 'utf8', 'radar/bge_live.py', '--cache', str(cache), '--no-browser', '--front'],
    cwd=stage, stdout=subprocess.PIPE, text=True, encoding='utf8',
    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
)
try:
    url = run.stdout.readline().strip()
    path = urlsplit(url)
    assert path.hostname == '127.0.0.1' and unquote(path.path).endswith('/AI前沿总览.html') and path.fragment == 'search'
    origin = 'http://' + path.netloc
    endpoint = urljoin(url, 'ask')
    def ask(text, origin_value=origin, pool='front', expected=200):
        payload = json.dumps(dict(query=text, pool=pool), ensure_ascii=False).encode('utf8')
        req = Request(endpoint, data=payload, headers={'Content-Type':'application/json', 'Origin':origin_value})
        raw = visit(req, expected)
        if expected == 200:
            return json.loads(raw)['rows']

    if (stage / 'AI前沿总览.html').exists():
        assert visit(urldefrag(url).url) == (stage / 'AI前沿总览.html').read_bytes()
        print('front page ok', flush=True)
    assert visit(urljoin(url, './')) == (stage / 'BGE全量检索.html').read_bytes()
    visit(urljoin(url, 'radar/front_bge.py'), 404)
    visit(origin + '/anything', 404)
    ask('abc', 'http://example.org', expected=403)
    ask('abc', 'http://example.org', pool='latest', expected=403)
    ask('  ', expected=400)
    ask('a'*501, expected=400)
    ask('abc', pool='absent', expected=400)
    print('legacy page, path, origin and input checks passed', flush=True)
    q=front['queries'][4]
    start=time.monotonic()
    rows=ask(q['text'])
    assert len(rows)==301
    assert all(r['rank']==j+1 and math.isfinite(r['score']) and (not j or r['score']<=rows[j-1]['score']) for j,r in enumerate(rows))
    assert rows[0]['id']==q['gold']
    by_id={r['id']:r for r in rows}
    assert all(all(by_id[r['id']][k]==v for k,v in r.items()) for r in front['rows'])
    err=max(abs(by_id[r['id']]['score']-s) for r,s in zip(front['rows'],q['scores']))
    assert err<2e-5
    print('POST front',len(rows),'first',rows[0]['id'],'max score error',err,'seconds',round(time.monotonic()-start,2),flush=True)
    start=time.monotonic()
    assert len(ask('语音助手被打断怎么办？'))==301
    print('warm query seconds',round(time.monotonic()-start,2),flush=True)
    start=time.monotonic()
    latest=ask(q['text'],pool='latest')
    cold=time.monotonic()-start
    def check_latest(results):
        assert len(results)==len(expected)==len({r['id'] for r in results})
        assert all(r['rank']==j+1 and math.isfinite(r['score']) and (not j or r['score']<=results[j-1]['score']) for j,r in enumerate(results))
        assert all(all(r[k] for k in ('id','title','text','url','date','type')) for r in results)
        assert Counter((r['url'],r['date']) for r in results)==Counter((r['url'],r['date'][:10]) for r in expected)
        assert sum(r['id'].startswith('feed:') for r in results)==len(snapshot['items'])
        assert sum(r['id'].startswith('ref:') for r in results)==len(refs)
    check_latest(latest)
    extended={r['id']:r for r in latest}
    diff=max(abs(extended[k]['score']-r['score']) for k,r in by_id.items())
    assert diff<2e-5
    print('POST latest',len(latest),'first',latest[0]['id'],'max fixed delta',diff,'incremental seconds',round(cold,2),flush=True)
    start=time.monotonic()
    check_latest(ask('甲骨文自由现金流和资本开支是多少？',pool='latest'))
    print('warm latest seconds',round(time.monotonic()-start,2),flush=True)
    start=time.monotonic()
    assert len(ask('人工智能金融研究'))==301
    print('return to fixed seconds',round(time.monotonic()-start,2),flush=True)
finally:
    if run.poll() is None:
        run.terminate()
    try:
        run.wait(timeout=12)
    except subprocess.TimeoutExpired:
        run.kill()
        run.wait()
    print('stopped',run.pid,flush=True)
