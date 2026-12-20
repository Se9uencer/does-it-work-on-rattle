"""Compile every crate with Rattle (no proofs), after its dependencies. Writes table.json. Run fetch.py first.
Each crate is compiled with the default features Cargo would pick for x86_64 Linux. Build scripts are not run: Rattle has none."""
import datetime, io, json, pathlib, re, shlex, tarfile
import box, resolve as R
JOBS, FILES = {}, {}                                             # key -> job; a key is (extern name, package, features, keys of dependencies)
def add_file(n, x): FILES[n] = x
def lib(p): l = R.TOML[p].get("lib", {}); return l.get("name", p.replace("-", "_")), l.get("path", "src/lib.rs"), l.get("proc-macro", False)
def job(root, n, ext, F, E, memo):
    if (n, ext) in memo: return memo[n, ext]
    ds, macros = [], []
    for k, p in sorted(E.get(n, {}).items()):
        if lib(p)[2]: macros.append(p); continue
        ds.append(job(root, p, k.replace("-", "_") if R.deps(n)[k]["pkg"] != k else lib(p)[0], F, E, memo))
    key = (ext, n, tuple(sorted(F[n])), tuple(sorted(d for d in ds))); memo[n, ext] = key
    if key not in JOBS:
        t = R.TOML[n]; v = t["package"]["version"]; d = f"{n}-{v}"; ver = re.match(r"(\d+)\.(\d+)\.(\d+)", v).groups()
        a = ["--edition", f"{ext}/{t['package'].get('edition', '2015')}"] + [x for f in sorted(F[n]) for x in ("--feature", f"{ext}/{f}")]
        for k, x in dict(VERSION=v, NAME=n, VERSION_MAJOR=ver[0], VERSION_MINOR=ver[1], VERSION_PATCH=ver[2], VERSION_PRE="").items(): a += ["--env", f"{ext}/CARGO_PKG_{k}={x}"]
        JOBS[key] = dict(id=len(JOBS), ext=ext, pkg=n, root=f"{d}/{lib(n)[1]}", args=a, deps=sorted(set(ds)), macros=macros, level=1 + max([JOBS[x]["level"] for x in ds], default=0))
    return key
def closure(j):
    out, todo = set(), list(j["deps"])
    while todo:
        k = todo.pop()
        if k not in out: out.add(k); todo += JOBS[k]["deps"]
    return sorted(out, key=lambda k: JOBS[k]["id"])
STD = " ".join(f"--interface $B/{l}/{l}.rti --codegen-interface $B/{l}/{l}.rtc" for l in "core access alloc os std".split())
def script(j):
    ds = [JOBS[k]["id"] for k in closure(j)]; o = f"/tmp/o/{j['id']}"; dep = " ".join(f"--interface /tmp/o/{d}.rti --codegen-interface /tmp/o/{d}.rtc" for d in ds)
    a = " ".join(map(shlex.quote, j["args"])); r = shlex.quote("/tmp/c/" + j["root"])
    run = lambda step, out: f"timeout 400 /rattle/bin/rattle {step} --crate-name {shlex.quote(j['ext'])} --threads 2 {STD} {dep} {a} --output {out} {r}"
    return (f"B=bazel-out/k8-fastbuild/bin/library; cd /rattle/toolchain/root\nfor d in {' '.join(map(str, ds))}; do [ -s /tmp/o/$d.rti -a -s /tmp/o/$d.rtc ] || {{ echo \"NODEP $d\" > {o}.txt; exit; }}; done\n"
            f"{{ {run('interface', o + '.rti')} --codegen-output {o}.rtc; echo \"interface $?\"; {run('bodies', o + '.rtb')} --export-output {o}.rtg; echo \"bodies $?\"; }} > {o}.txt 2>&1; rm -f {o}.rtb {o}.rtg\n")
RUN = r'''mkdir /tmp/c /tmp/o; cd /tmp; tar xf -; for l in $(ls j | sort -n); do ls j/$l/* | xargs -P 5 -n 1 bash; done; tar cf - o/*.txt'''
def run():
    b = io.BytesIO(); tf = tarfile.open(fileobj=b, mode="w")
    def put(n, x): h = tarfile.TarInfo(n); h.size = len(x); tf.addfile(h, io.BytesIO(x))
    for n, x in FILES.items(): put("c/" + n, x)
    for j in JOBS.values(): put(f"j/{j['level']}/{j['id']}.sh", script(j).encode())
    tf.close()
    o = tarfile.open(fileobj=io.BytesIO(box.run(RUN, b.getvalue())))
    for j in JOBS.values():
        x = o.extractfile(f"o/{j['id']}.txt").read().decode(errors="replace").replace("/tmp/c/", ""); j["log"] = x
        i = x.find("\ninterface "); i = 0 if x.startswith("interface ") else i + 1
        j["iface"], j["ok"] = "interface 0" in x, x.endswith("bodies 0\n"); j["own"] = x if x.startswith("NODEP") else x[:i] if not j["iface"] else x[i:].split("\n", 1)[1]
CONTROLS = {"c_base": ("", "pub struct T(pub u8); impl T { pub fn get(&self) -> u8 { self.0 } }"), "c_user": ('c_base = "1"', "pub fn f() -> u8 { c_base::T(1).get() }"),
    "c_renamed": ('other = {version = "1", package = "c_base"}', "pub fn f() -> u8 { other::T(1).get() }"), "c_badbody": ("", "pub fn f() -> u8 { true }"), "c_badface": ("", "pub fn f(x: Nope) {}"),
    "c_on_badbody": ('c_badbody = "1"', "pub fn g() -> u8 { c_badbody::f() }"), "c_on_badface": ('c_badface = "1"', "pub fn g() {}"), "c_wrong": ('c_base = "1"', "pub fn f() -> bool { c_base::T(1).get() }"),
    "c_feature": ("", '#[cfg(not(feature = "std"))] compile_error!("x"); pub const V: &str = env!("CARGO_PKG_VERSION");')}
def main():
    import tomllib
    for n, (d, src) in CONTROLS.items():
        R.CR[n] = dict(name=n, version="1.0.0"); R.TOML[n] = tomllib.loads(f'[package]\nname="{n}"\nversion="1.0.0"\nedition="2021"\n[features]\ndefault=["std"]\nstd=[]\n[dependencies]\n{d}'); add_file(f"{n}-1.0.0/src/lib.rs", src.encode())
    top = [c["name"] for c in json.load(open("crates.json")) + R.MORE]; roots, missing = {}, {}
    for n in top + list(CONTROLS):
        F, E, miss = R.resolve(n); missing[n] = sorted(p for _, p, _ in miss)
        if not lib(n)[2]: roots[n] = job(n, n, lib(n)[0], F, E, {})
    for p in {j["pkg"] for j in JOBS.values()} - set(CONTROLS):
        base = pathlib.Path("crates", f'{p}-{R.CR[p]["version"]}')
        for f in base.rglob("*.rs"):
            x = f.read_bytes(); add_file(str(f.relative_to("crates")), x)
            for m in re.findall(rb'include_str!\(\s*"([^"]+\.md)"', x):  # docs we didn't keep: an empty stand-in
                q = (f.parent / m.decode()).resolve()
                if q.is_relative_to(base.resolve()): add_file(str(q.relative_to(pathlib.Path("crates").resolve())), b"")
    print(len(JOBS), "compile jobs for", len(top), "crates"); run()
    good = lambda k: JOBS[k]["ok"] and not JOBS[k]["macros"]; out = {}
    for n in top + list(CONTROLS):
        if n not in roots: out[n] = dict(status="proc macro"); continue
        j = JOBS[roots[n]]; cl = closure(j); bad = [JOBS[k] for k in cl if not JOBS[k]["ok"] and not JOBS[k]["log"].startswith("NODEP")]
        macros = sorted({m for k in cl + [roots[n]] for m in JOBS[k]["macros"]}); own = None if j["log"].startswith("NODEP") else j["ok"]
        st = "works" if j["ok"] and not bad and not macros and not missing[n] else "own code stops it" if own is False else "a dependency stops it"
        out[n] = dict(status=st, own=own, bad_deps=sorted({b["pkg"] for b in bad}), macros=macros, missing=missing[n], direct_macros=j["macros"], features=list(roots[n][2]), build_script=bool(R.TOML[n]["package"].get("build")), log=j["own"])
    want = dict(c_base="works", c_user="works", c_renamed="works", c_feature="works", c_badbody="own code stops it", c_badface="own code stops it", c_wrong="own code stops it", c_on_badbody="a dependency stops it", c_on_badface="a dependency stops it")
    for n, w in want.items(): assert out[n]["status"] == w, (n, out[n])
    print("all", len(want), "controls right"); [out.pop(n) for n in CONTROLS]
    json.dump(dict(tested=str(datetime.date.today()), rattle=json.load(open("rattle-version.json"))["commit"], crates=out, jobs={f'{j["pkg"]} {" ".join(k[2])}': dict(ok=j["ok"], log=j["own"]) for k, j in JOBS.items() if j["pkg"] not in CONTROLS}), open("table.json", "w"), indent=1)
    from collections import Counter
    print(Counter(x["status"] for x in out.values()))
    for n, x in out.items():
        e = re.findall(r"^error: (.*)\n *--> (\S+)", x.get("log", ""), re.M); u = list(dict.fromkeys(m for m, _ in e))
        print(f'{x["status"]:22}{n:26}', "deps:" + ",".join(x.get("bad_deps", [])), "macros:" + ",".join(x.get("macros", [])), f"{len(e)}e", " | ".join(m[:110] for m in u[:3]) or x.get("log", "").strip()[:150].replace("\n", " "))
if __name__ == "__main__": main()
