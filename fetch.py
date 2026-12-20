"""Download the exact crate versions in crates.json and extra.json from crates.io, check SHA-256, and keep only .rs files and Cargo.toml."""
import hashlib, io, json, pathlib, tarfile, time, urllib.request as u
def get(url):
    for k in range(4):
        try: return u.urlopen(u.Request(url, headers={"User-Agent": "does-it-work-on-rattle"}), timeout=60).read()
        except Exception as e: err = e; time.sleep(2 + 3*k)
    raise err
def unpack(blob, sha):
    assert hashlib.sha256(blob).hexdigest() == sha, "checksum mismatch"
    tf = tarfile.open(fileobj=io.BytesIO(blob))
    for m in tf:
        p = pathlib.PurePosixPath(m.name)
        if m.isfile() and not p.is_absolute() and ".." not in p.parts and (p.suffix == ".rs" or len(p.parts) == 2 and p.name == "Cargo.toml"):
            f = pathlib.Path("crates") / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(tf.extractfile(m).read())
if __name__ == "__main__":
    cs = json.load(open("crates.json")) + json.load(open("extra.json"))
    for c in cs:
        if not pathlib.Path("crates", f'{c["name"]}-{c["version"]}').exists():
            unpack(get(f'https://static.crates.io/crates/{c["name"]}/{c["name"]}-{c["version"]}.crate'), c["sha256"]); time.sleep(1)
    print(len(cs), "crates ready")
