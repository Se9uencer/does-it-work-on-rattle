"""Compile and run every program in smoke-test/ and workarounds/ with Rattle, and compare what it prints with its `//=` lines.
smoke-test/NAME.rs uses the library NAME. workarounds/NAME.rs does the job without it. Run table.py first."""
import io, json, pathlib, shlex, sys, tarfile
import box, resolve as R, table as T
STD = "core,access,alloc,os,std"
def read(path):
    """-> (explanation, expected lines, code)"""
    ls = path.read_text("utf8").splitlines(); i = next((i for i, l in enumerate(ls) if not l.startswith("//")), len(ls)); head = ls[:i]
    return " ".join(l[2:].strip() for l in head if not l.startswith("//=")), [l[3:].removeprefix(" ") for l in head if l.startswith("//=")], "\n".join(ls[i:]).strip() + "\n"
def program(name, uses):
    """The shell lines that build and run one program."""
    js = []
    if uses:
        F, E, _ = R.resolve(uses); key = T.job(uses, uses, T.lib(uses)[0], F, E, {}); js = [T.JOBS[k] for k in T.closure(T.JOBS[key])] + [T.JOBS[key]]
    js.sort(key=lambda j: j["level"]); a = " ".join(shlex.quote(x) for j in js for x in j["args"]); seen = []
    for j in js: a += " " + shlex.quote(f"{j['ext']}=/tmp/c/crates/{j['root']},{','.join([STD] + seen)}"); seen.append(j["ext"])
    src = f"main=/tmp/c/{name}.rs,{','.join([STD] + seen)}"; out = "/tmp/o/" + name.replace("/", "_")
    return (f"cd /rattle/toolchain/root; B=bazel-out/k8-fastbuild/bin/library; a=; for l in core access heap global alloc os std; do a=\"$a $l=$B/$l/$l.rti\"; done\n"
            f"timeout 300 /rattle/bin/rattle build --crate-name main --edition main/2021 --unproved --threads 2 --output {out}.bin $a {a} {shlex.quote(src)} > {out}.log 2>&1 && timeout 20 {out}.bin > {out}.out 2>> {out}.log || echo \"stopped with $?\" >> {out}.log\n"), js
def main():
    table = json.load(open("table.json"))["crates"]; files = sorted(pathlib.Path("smoke-test").glob("*.rs")) + sorted(pathlib.Path("workarounds").glob("*.rs")); bad, want = [], {}
    b = io.BytesIO(); tf = tarfile.open(fileobj=b, mode="w"); packed = set()
    for f in files:
        name = f.with_suffix("").as_posix(); text, lines, code = read(f)
        if f.stem not in table: bad.append(f"{f}: {f.stem} isn't in the table. Name the file after a library that is."); continue
        if not lines: bad.append(f"{f}: add at least one `//= ` line with the output you expect."); continue
        if f.parent.name == "workarounds" and not text: bad.append(f"{f}: start with a `// ` line that explains the workaround."); continue
        sh, js = program(name, f.stem if f.parent.name == "smoke-test" else None); want[name] = lines
        for n, x in ((f"{name}.rs", code.encode()), (f"run/{f.parent.name}_{f.stem}.sh", sh.encode())): h = tarfile.TarInfo(n); h.size = len(x); tf.addfile(h, io.BytesIO(x))
        for j in js:
            d = j["root"].split("/")[0]
            if d not in packed: packed.add(d); [tf.add(p, p.as_posix()) for p in pathlib.Path("crates", d).rglob("*.rs")]
    tf.close()
    o = tarfile.open(fileobj=io.BytesIO(box.run("mkdir /tmp/c /tmp/o; cd /tmp/c; tar xf - --no-same-owner; ls run/*.sh | xargs -P 4 -n 1 bash; cd /tmp/o; tar cf - --exclude='*.bin' .", b.getvalue()))); names = set(o.getnames())
    for name, lines in want.items():
        s = "./" + name.replace("/", "_"); get = lambda e: o.extractfile(s + e).read().decode(errors="replace") if s + e in names else ""
        ok = get(".out").splitlines() == lines and "stopped with" not in get(".log"); print("ok  " if ok else "FAIL", name)
        if not ok: bad.append(f"{name}.rs\n  expected: {lines}\n  printed:  {get('.out').splitlines()[:20]}\n  {get('.log')[:1500]}")
    if bad: sys.exit("\n" + "\n\n".join(bad))
    json.dump(sorted(n.split("/")[1] for n in want if n.startswith("smoke")), open("smoke.json", "w")); print(len(want), "programs gave the expected output")
if __name__ == "__main__": main()
