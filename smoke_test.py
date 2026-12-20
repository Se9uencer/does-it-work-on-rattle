"""Build and run one program that uses all 11 crates that compile (run fetch.py first)."""
import io, pathlib, tarfile
import box, resolve as R, table as T
N = "bitflags cfg-if unicode-ident ryu strsim semver scopeguard fastrand equivalent toml_datetime rustc-hash".split()
WANT = "bitflags 3|cfg-if 1|unicode-ident true false|ryu 1.234|strsim 3|semver true|scopeguard 7|fastrand true|equivalent true|toml_datetime 19|rustc-hash true".split("|")
b = io.BytesIO(); tf = tarfile.open(fileobj=b, mode="w"); tf.add("smoke-test/main.rs", "main.rs"); std = "core,access,alloc,os,std"; a = ""; names = []
for n in N:
    F, E, _ = R.resolve(n); assert not E.get(n), n; d = f'{n}-{R.CR[n]["version"]}'; x = T.lib(n)[0]; names.append(x)
    for f in pathlib.Path("crates", d).rglob("*.rs"): tf.add(f, str(f.relative_to("crates")))
    a += f" --edition {x}/{R.TOML[n]['package'].get('edition', '2015')}" + "".join(f" --feature {x}/{f}" for f in sorted(F[n])) + f" {x}=/tmp/c/{d}/{T.lib(n)[1]},{std}"
tf.close()
sh = f'''mkdir /tmp/c; cd /tmp/c; tar xf -; cd /rattle/toolchain/root; B=bazel-out/k8-fastbuild/bin/library; a=; for l in core access heap global alloc os std; do a="$a $l=$B/$l/$l.rti"; done
/rattle/bin/rattle build --crate-name main --unproved --threads 8 --output /tmp/main $a {a} main=/tmp/c/main.rs,{std},{",".join(names)} >&2 && /tmp/main'''
out = box.run(sh, b.getvalue()).decode(); print(out); assert out.splitlines() == WANT; print("all 11 gave the expected answers")
