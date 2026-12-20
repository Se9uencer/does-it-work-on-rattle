"""Refresh crates.json with today's N most-downloaded crates (latest stable versions). Then delete extra.json and run fetch_deps.py."""
import hashlib, io, json, pathlib, sys, tarfile, time, urllib.request as u
N = int(sys.argv[1]); out = pathlib.Path("crates"); H = {"User-Agent": "does-it-work-on-rattle"}
def get(url):
    for k in range(4):
        try: return u.urlopen(u.Request(url, headers=H), timeout=60).read()
        except Exception as e: err = e; time.sleep(2 + 3*k)
    raise err
top = []
for page in range(1, (N + 99)//100 + 1):
    top += json.loads(get(f"https://crates.io/api/v1/crates?sort=downloads&per_page=100&page={page}"))["crates"]; time.sleep(1)
rows, size = [], 0
for c in top[:N]:
    name, ver = c["id"], c["max_stable_version"] or c["max_version"]
    meta = json.loads(get(f"https://crates.io/api/v1/crates/{name}/{ver}"))["version"]; time.sleep(1)  # crates.io asks for 1 request a second
    blob = get(f"https://static.crates.io/crates/{name}/{name}-{ver}.crate"); size += len(blob)
    assert hashlib.sha256(blob).hexdigest() == meta["checksum"], name
    n, tf = 0, tarfile.open(fileobj=io.BytesIO(blob))
    for m in tf:
        p = pathlib.PurePosixPath(m.name)
        if not m.isfile() or p.is_absolute() or ".." in p.parts or not (p.suffix == ".rs" or len(p.parts) == 2 and p.name == "Cargo.toml"): continue
        f = out/p; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(tf.extractfile(m).read()); n += p.suffix == ".rs"
    rows.append(dict(name=name, version=ver, sha256=meta["checksum"], downloads=c["downloads"], edition=meta.get("edition"), rs_files=n))
json.dump(rows, open("crates.json", "w"), indent=1); print(len(rows), "crates,", round(size/1e6, 1), "MB downloaded")
