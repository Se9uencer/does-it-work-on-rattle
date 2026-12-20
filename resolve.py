"""A small Cargo resolver for the fetched crates: default features, x86_64 Linux (gnu), no dev-dependencies."""
import json, re, tomllib
import os
CR, TOML, EXTRA = {}, {}, json.load(open("extra.json")) if os.path.exists("extra.json") else []
def load():
    for c in json.load(open("crates.json")) + EXTRA:
        CR[c["name"]] = c; TOML[c["name"]] = tomllib.load(open(f'crates/{c["name"]}-{c["version"]}/Cargo.toml', "rb"))
load()
ON = {"unix", "target_thread_local", 'target_os="linux"', 'target_arch="x86_64"', 'target_env="gnu"', 'target_family="unix"', 'target_pointer_width="64"', 'target_endian="little"', 'target_vendor="unknown"',
      *(f'target_has_atomic="{x}"' for x in ("8", "16", "32", "64", "ptr")), 'panic="unwind"', *(f'target_feature="{x}"' for x in ("sse", "sse2"))}
def cfg(s):
    if not s.startswith("cfg("): return s == "x86_64-unknown-linux-gnu"
    t = re.findall(r'\w+\s*=\s*"[^"]*"|\w+|[(),]', s[3:]); i = 0
    def ev():
        nonlocal i
        w = t[i]; i += 1
        if i < len(t) and t[i] == "(":
            i += 1; v = []
            while t[i] != ")":
                if t[i] == ",": i += 1
                else: v.append(ev())
            i += 1; return {"all": all, "any": any, "not": lambda v: not v[0]}[w](v)
        return w == "true" or re.sub(r"\s", "", w) in ON
    i = 1; return ev()
def deps(n):
    t = TOML[n]; out = {}
    for d in [t.get("dependencies", {})] + [v.get("dependencies", {}) for k, v in t.get("target", {}).items() if cfg(k)]:
        for k, v in d.items():
            v = {"version": v} if isinstance(v, str) else v; o = out.setdefault(k, dict(pkg=v.get("package", k), req=v.get("version", "*"), opt=True, default=False, features=set()))
            o["opt"] &= v.get("optional", False); o["default"] |= v.get("default-features", True); o["features"] |= set(v.get("features", []))
    return out
def fits(req, ver):
    r = re.match(r"\s*([\^~=<>]*)\s*(\d+)(?:\.(\d+))?(?:\.(\d+))?", req)
    if not r: return True
    op, a = r.group(1), [int(x) if x else None for x in r.groups()[1:]]; v = [int(x) for x in re.match(r"(\d+)\.(\d+)\.(\d+)", ver).groups()]; lo = [x or 0 for x in a]
    if v < lo: return False
    if op == ">=": return all(not re.match(r"\s*<\s*\d", p) or v < [int(x) for x in (re.findall(r"\d+", p) + ["0", "0"])[:3]] for p in req.split(",")[1:])
    k = next((i for i, x in enumerate(lo) if x), 2 if a[2] is not None else 1 if a[1] is not None else 0); return v[:k+1] == lo[:k+1]
def resolve(root):
    """-> ({crate: features}, {crate: {extern name: crate}}, missing [(needed by, crate, requirement)])"""
    F, E, miss, todo = {}, {}, set(), [(root, "default")]; F[root] = set(); weak = set()
    def use(n, k):
        d = deps(n)[k]; p = d["pkg"]
        if p not in CR or not fits(d["req"], CR[p]["version"]): miss.add((n, p, d["req"])); return None
        first = k not in E.setdefault(n, {}); E[n][k] = p
        if p not in F: F[p] = set(); start(p)
        if first: todo.extend((p, f) for f in d["features"] | ({"default"} if d["default"] else set()))
        return p
    def start(n):
        for k, d in deps(n).items():
            if not d["opt"]: use(n, k)
    start(root)
    while True:
        if not todo: todo = [(E[n][k], g) for n, k, g in weak if k in E.get(n, {}) and g not in F[E[n][k]] and (g in TOML[E[n][k]].get("features", {}) or g in deps(E[n][k]))]
        if not todo: break
        n, f = todo.pop(); fs = TOML[n].get("features", {}); D = deps(n)
        if f in F[n]: continue
        if f not in fs and f not in D: continue
        F[n].add(f)
        if f not in fs:
            use(n, f); continue
        for x in fs[f]:
            if x.startswith("dep:"):
                if x[4:] in D: use(n, x[4:])
            elif "/" in x:
                k, g = x.split("/")
                if k.endswith("?"): weak.add((n, k[:-1], g))
                elif k in D:
                    if D[k]["opt"] and (k in fs or not any("dep:" + k in y for y in fs.values())): todo.append((n, k))
                    p = use(n, k); p and todo.append((p, g))
            else: todo.append((n, x))
    return F, E, miss
if __name__ == "__main__":
    assert cfg('cfg(all(unix, not(target_os = "aix")))') and not cfg("cfg(windows)") and fits("0.2.3", "0.2.9") and not fits("0.2", "0.3.1") and fits("1", "1.9.0") and fits(">=1, <3", "2.0.0")
    from collections import defaultdict
    M = defaultdict(set); n = 0
    for c in CR:
        F, E, miss = resolve(c); n += bool(miss)
        for by, p, r in miss: M[(p, r)].add(by)
    print(n, "of 100 need something we don't have:")
    for k, v in sorted(M.items(), key=lambda x: -len(x[1])): print("  ", k, "needed by", sorted(v), "| have", CR[k[0]]["version"] if k[0] in CR else None)
    for c in ("hashbrown", "regex", "rand", "tokio", "serde_json", "idna"): F, E, _ = resolve(c); print(c, {k: sorted(v) for k, v in F.items()})
