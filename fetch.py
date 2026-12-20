"""Download every library from crates.io, check SHA-256, and keep only .rs files and Cargo.toml.
crates.json and extra.json pin the top 100 and their helpers. more-libraries.txt adds others; helpers they need are added to extra.json."""
import hashlib, io, json, pathlib, re, sys, tarfile, time, urllib.request as u
SKIP = {"aws-lc-sys"}                                            # ponytail: a large C library; Rattle has no build scripts to build it
def get(url):
    for k in range(4):
        try: return u.urlopen(u.Request(url, headers={"User-Agent": "does-it-work-on-rattle"}), timeout=60).read()
        except Exception as e: err = e; time.sleep(2 + 3*k)
    raise err
def index(name):
    assert re.fullmatch(r"[A-Za-z0-9_-]+", name), f"not a library name: {name!r}"
    n = name.lower(); path = f"{n[:2]}/{n[2:4]}/{n}" if len(n) > 3 else f"{len(n)}/{n[0]}/{n}" if len(n) == 3 else f"{len(n)}/{n}"
    time.sleep(1); return [json.loads(l) for l in get("https://index.crates.io/" + path).decode().splitlines()]
def fetch(c):
    name, v = c["name"], c["version"]
    assert re.fullmatch(r"[A-Za-z0-9_-]+", name) and re.fullmatch(r"\d+\.\d+\.\d+([+-][0-9A-Za-z.+-]+)?", v), (name, v)
    if pathlib.Path("crates", f"{name}-{v}").exists(): return
    blob = get(f"https://static.crates.io/crates/{name}/{name}-{v}.crate"); time.sleep(1)
    assert hashlib.sha256(blob).hexdigest() == c["sha256"], f"checksum mismatch: {name}"
    tf = tarfile.open(fileobj=io.BytesIO(blob))
    for m in tf:
        p = pathlib.PurePosixPath(m.name)
        if m.isfile() and not p.is_absolute() and ".." not in p.parts and p.parts[0] == f"{name}-{v}" and (p.suffix == ".rs" or len(p.parts) == 2 and p.name == "Cargo.toml"):
            f = pathlib.Path("crates") / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(tf.extractfile(m).read())
def wanted():
    """more-libraries.txt -> [(name, version)]"""
    out = []
    for i, l in enumerate(open("more-libraries.txt", encoding="utf8"), 1):
        w = l.split("#")[0].split()
        if w and len(w) != 2: sys.exit(f"more-libraries.txt line {i}: write a name and a version, like `hex 0.4.3`")
        if w: out.append(tuple(w))
    return out
def main():
    top = json.load(open("crates.json")); p = pathlib.Path("extra.json"); extra = json.loads(p.read_text()) if p.exists() else []; more = []; have = {c["name"]: c["version"] for c in top + extra}
    for name, v in wanted():
        if name in {c["name"] for c in top}: sys.exit(f"{name} is already in the top 100")
        if have.get(name, v) != v: sys.exit(f"{name} is already tested as a helper, with version {have[name]}. Use that version.")
        row = next((r for r in index(name) if r["vers"] == v), None) or sys.exit(f"crates.io has no {name} {v}")
        more.append(dict(name=row["name"], version=v, sha256=row["cksum"]))
    for c in top + extra + more: fetch(c)
    json.dump(more, open("more.json", "w"), indent=1)
    import resolve as R
    roots = [c["name"] for c in top + more]
    while need := {(q, r) for c in roots for _, q, r in R.resolve(c)[2] if q not in SKIP and q not in R.CR}:
        for q in sorted({q for q, _ in need}):
            fits = [r for r in index(q) if not r["yanked"] and "-" not in r["vers"].split("+")[0] and all(R.fits(x, r["vers"]) for y, x in need if y == q)]
            if not fits: sys.exit(f"no version of {q} fits every library that needs it")
            r = max(fits, key=lambda r: [int(x) for x in r["vers"].split("+")[0].split(".")]); R.EXTRA.append(dict(name=q, version=r["vers"], sha256=r["cksum"]))
            fetch(R.EXTRA[-1]); json.dump(R.EXTRA, open("extra.json", "w"), indent=1); R.load(); print("helper:", q, r["vers"])
    print(len(R.CR), "libraries ready")
if __name__ == "__main__": main()
