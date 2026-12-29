from pathlib import Path
w=Path(__file__).resolve().parent
h=w.parents[1]/'outputs/radar'
s=(h/'front_bge.py').read_text('utf-8-sig')
def fix(a,b):
    global s
    if a not in s: raise ValueError(a)
    s=s.replace(a,b,1)
fix('or u.password or not u.path or re.search(r\'[\\s\\\\<>"]\', url)', 'or u.password or re.search(r\'[\\x00-\\x20\\s\\\\<>"]\', url)')
fix('def _snapshot():\n    import refresh\n    data = refresh.prior(refresh.OUT)', 'def _snapshot(data=None):\n    if data is None:\n        import refresh\n        data = refresh.prior(refresh.OUT)')
fix('def _refs():\n    data = json.loads', 'def _refs(data=None):\n    if data is None:\n        data = json.loads')
fix('''            a, ia = _documents(self.enc, tuple(texts[:i]))
            b, ib = _snapshot_vectors(self.enc, tuple(texts[i:j]))
            c, ic = _ref_vectors(self.enc, tuple(texts[j:]))
            return np.concatenate((a, b, c)), np.concatenate((ia, ib + len(a), ic + len(a) + len(b)))''', '''            if not 0 <= i <= j <= len(texts) or not texts:
                raise ValueError("候选为空或分段边界无效")
            vectors, offsets, start = [], [], 0
            for encoder, section in ((_documents, texts[:i]), (_snapshot_vectors, texts[i:j]),
                                     (_ref_vectors, texts[j:])):
                if not section:
                    continue
                matrix, starts = encoder(self.enc, tuple(section))
                vectors.append(matrix)
                offsets.append(starts + start)
                start += len(matrix)
            return np.concatenate(vectors), np.concatenate(offsets)''')
(w/'front_bge.py').write_text(s,encoding='utf8')
s=(h/'front_topics.py').read_text('utf-8-sig')
fix('import json','import json\nimport os\nimport tempfile')
fix('bank = front_bge._snapshot()', 'bank = front_bge._snapshot(snapshot)')
fix('    FILE.write_text(raw, encoding="utf8")','''    # Prevent partial JSON when the job stops mid-write or another process reads the file.
    fd, path = tempfile.mkstemp(prefix=FILE.name + ".", suffix=".tmp", dir=FILE.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf8") as f:
            f.write(raw)
        if json.loads(Path(path).read_text(encoding="utf8")) != result:
            raise ValueError("专题结果写入校验失败")
        if refresh.prior(refresh.OUT)["stamp"] != result["stamp"]:
            raise RuntimeError("写入期间快照更新，请重新运行。")
        os.replace(path, FILE)
    finally:
        Path(path).unlink(missing_ok=True)''')
(w/'front_topics.py').write_text(s,encoding='utf8')
