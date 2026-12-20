"""Refresh only: fetch what the crates depend on and we lack: newest version that fits, SHA-256 checked, .rs files and Cargo.toml only. Adds to extra.json."""
import hashlib, io, json, pathlib, tarfile, time, urllib.request as u
import resolve as R
SKIP = {"aws-lc-sys"}                                            # ponytail: a large C library; Rattle has no build scripts to build it
def get(url):
    for k in range(4):
        try: return u.urlopen(u.Request(url, headers={"User-Agent": "does-it-work-on-rattle"}), timeout=60).read()
        except Exception as e: err = e; time.sleep(2 + 3*k)
    raise err
top = [c["name"] for c in json.load(open("crates.json"))]; extra, size, left = R.EXTRA, 0, set()
while True:
    need = {(p, r) for c in top for _, p, r in R.resolve(c)[2] if p not in SKIP and p not in R.CR}
    left = {(by, p, r) for c in top for by, p, r in R.resolve(c)[2]}
    if not need: break
    for p in sorted({p for p, _ in need}):
        reqs = [r for q, r in need if q == p]; path = f"{p[:2]}/{p[2:4]}/{p}" if len(p) > 3 else f"{len(p)}/{p[0]}/{p}" if len(p) == 3 else f"{len(p)}/{p}"
        vs = [json.loads(l) for l in get("https://index.crates.io/" + path).decode().splitlines()]; time.sleep(1)
        vs = [v for v in vs if not v["yanked"] and "-" not in v["vers"].split("+")[0] and all(R.fits(r, v["vers"]) for r in reqs)]
        v = max(vs, key=lambda v: [int(x) for x in v["vers"].split("+")[0].split(".")])
        blob = get(f"https://static.crates.io/crates/{p}/{p}-{v['vers']}.crate"); time.sleep(1); size += len(blob)
        assert hashlib.sha256(blob).hexdigest() == v["cksum"], p
        tf = tarfile.open(fileobj=io.BytesIO(blob))
        for m in tf:
            q = pathlib.PurePosixPath(m.name)
            if m.isfile() and not q.is_absolute() and ".." not in q.parts and (q.suffix == ".rs" or len(q.parts) == 2 and q.name == "Cargo.toml"):
                f = pathlib.Path("crates") / q; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(tf.extractfile(m).read())
        extra.append(dict(name=p, version=v["vers"], sha256=v["cksum"])); json.dump(extra, open("extra.json", "w"), indent=1); R.load(); print(p, v["vers"])
print(len(extra), "extra crates,", round(size/1e6, 1), "MB; still missing:", sorted(left))
