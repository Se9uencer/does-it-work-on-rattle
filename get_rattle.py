"""Download the Rattle build named in rattle-version.json (about 1.2 GB), check its SHA-256, and unpack it into rattle-toolchain/."""
import hashlib, json, pathlib, shutil, subprocess, sys, urllib.request as u
V, D, F = json.load(open("rattle-version.json")), pathlib.Path("rattle-toolchain"), pathlib.Path("rattle.tar.gz")
if (D / "ready").exists() and (D / "ready").read_text() == V["sha256"]: sys.exit(print("already there"))
if D.exists(): sys.exit("rattle-toolchain/ holds another build or a half-finished one. Delete that folder and run this again.")
with u.urlopen(u.Request(V["url"], headers={"User-Agent": "does-it-work-on-rattle"}), timeout=120) as r, open(F, "wb") as f: shutil.copyfileobj(r, f, 1 << 20)
with open(F, "rb") as f: assert hashlib.file_digest(f, "sha256").hexdigest() == V["sha256"], "checksum mismatch: not unpacking"
D.mkdir(); subprocess.run(["tar", "xzf", F, "-C", D, "--strip-components=1"], check=True)
(D / "ready").write_text(V["sha256"]); F.unlink(); print("Rattle", V["commit"], "is ready")
