"""table.json, smoke.json and workarounds/ -> index.html, a searchable page with no outside files. Run table.py and run_examples.py first."""
import datetime, html, json, pathlib, re
from collections import Counter
import resolve as R
T = json.load(open("table.json")); C, H = T["crates"], T["jobs"]; top = json.load(open("crates.json")) + R.MORE
from run_examples import read
REPO = "https://github.com/Se9uencer/does-it-work-on-rattle"
SMOKE, FIX = set(json.load(open("smoke.json"))), {f.stem: read(f) for f in pathlib.Path("workarounds").glob("*.rs")}
KINDS = [  # (pattern in the first error, short name, plain words); the first match wins
 (r"unions", "Union", "Uses a union, which Rattle doesn't have."),
 (r"static mut", "Changeable global", "Uses static mut (a global that can change), which Rattle doesn't have."),
 (r"`include`", "include!", "Pulls in another file with include!, which Rattle doesn't have."),
 (r"proc_macro", "Compiler plugin", "Needs Rust's proc_macro library, which Rattle doesn't have."),
 (r"lacks an item|ONCE_INIT|`Command`|doesn't implement `TryFrom|no method `join`", "Missing library piece", "Uses a part of Rust's standard library that Rattle doesn't have."),
 (r"no file was read", "Files from a macro", "Uses a macro to bring in files, in a way Rattle doesn't allow."),
 (r"named `arch`", "Processor code", "Uses processor-specific code, which Rattle doesn't have."),
 (r"`GlobalAlloc`|`read_volatile`", "Missing library piece", "Uses a part of Rust's standard library that Rattle doesn't have."),
 (r"const parameters other than", "128-bit setting", "Uses a 128-bit number as a type setting, which Rattle doesn't support yet."),
 (r"needs an impl of `Deref`", "Pointer trait", "Needs references to have the Deref trait, which Rattle doesn't support yet."),
 (r"zerofrom_derive", "Compiler plugin", "Needs a procedural macro, and Rattle doesn't have those."),
 (r"found `\{closure\}`", "Function address", "Turns a function's address into a number, which Rattle refuses here."),
 (r"pattern may not match", "Pattern rule", "Uses a pattern that Rattle thinks may not match."),
 (r"constant can't depend", "Generic constant", "Has a constant that depends on a generic type, which Rattle doesn't allow here."),
 (r"delete this override", "clone_from", "Writes its own clone_from, which Rattle doesn't allow."),
 (r"every type is `Drop`", "Drop rule", "Uses Drop as a condition, which Rattle doesn't allow."),
 (r"keyword isn't supported", "Old syntax", "Uses the old try! macro, which Rattle can't read."),
 (r"unknown attribute", "Unknown attribute", "Uses a compiler attribute that Rattle doesn't know."),
 (r"no size|an argument of this trait|impl for `str` or a slice|can't be `str`|for a `dyn`|found `&_`", "Unsized type", "Uses text, lists or trait objects directly as types, in a way Rattle can't handle."),
]
def why(name, log):
    m = re.search(r"^error: (.*)\n *--> (\S+)\n.*\n *\d+ \| (.*)", log, re.M)
    if not m: return None
    msg, at, code = m.groups()
    for p, k, w in KINDS:
        if re.search(p, msg): return k, w, at, code.strip()
    if "no bound in scope" in msg:
        return ("Pin", "Adds a trait to Pin, which is only an alias in Rattle.", at, code.strip()) if "Pin<" in code else ("Pointer trait", "Treats &mut as a DerefMut type, which Rattle doesn't support yet.", at, code.strip())
    return "Other", msg, at, code.strip()
def short(d):                                                    # why a dependency fails, in a word or two
    logs = [h["log"] for k, h in H.items() if k.split(" ")[0] == d and not h["ok"]]
    w = next((w for w in (why(d, l) for l in logs) if w), None); return f"{d} ({w[0].lower()})" if w and w[0] != "Other" else d
rows = []
for i, c in enumerate(top, 1):
    n = c["name"]; x = C[n]; s = x["status"]; r = why(n, x["log"]) if s.startswith("own") else None; e = html.escape
    if s == "works" and n.startswith("windows"): k, t = "empty", "Windows only. There is nothing for it to do on Linux, so it compiles."
    elif s == "works" and n in SMOKE: k, t = "works", "Compiled, and gave the right answers in a small test program."
    elif s == "works": k, t = "compiles", "Compiled, but nobody has written a test program for it yet."
    elif s == "proc macro": k, t = "own", "<b>Compiler plugin.</b> It is a procedural macro, and Rattle doesn't have those."
    elif r: k, t = "own", f"<b>{e(r[0])}.</b> {e(r[1])}<code>{e(r[2])}</code><code>{e(r[3])}</code>"
    elif s.startswith("own"): k, t = "own", "Rattle stopped without naming a line. See table.json."
    else:
        k = "dep"; b = x["bad_deps"]; parts = [short(d) for d in b] + [f"{m} (compiler plugin)" for m in x["macros"]]
        t = ("Needs " + ", ".join(e(p) for p in parts) + (", which doesn't compile." if len(parts) == 1 else ", which don't compile.") if parts else "") + (f" Also needs {e(', '.join(x['missing']))}, which wasn't tried." if x["missing"] else "") + " Its own code wasn't reached."
    if n in FIX: t += f"<details><summary>Workaround</summary><p>{e(FIX[n][0])}</p><pre>{e(FIX[n][2])}</pre></details>"
    rows.append((i if i <= 100 else "+", n, c["version"], k, t, r[0] if r else "Compiler plugin" if s == "proc macro" else ""))
cnt = Counter(r[3] for r in rows); kinds = Counter(r[5] for r in rows if r[5]); block = Counter(b for x in C.values() for b in x.get("bad_deps", []) if b in C)
assert sum(cnt.values()) == len(top) and not set(FIX) - {r[1] for r in rows}
day = datetime.date.fromisoformat(T["tested"]); day = f"{day.day} {day:%B %Y}"; more = len(top) - 100
LABEL = dict(works="Works", compiles="Compiles, not run", own="Doesn't compile", dep="Blocked by a dependency", empty="Nothing to test")
body = "\n".join(f'<tr data-k="{k}"><td class="n">{i}</td><th scope="row">{html.escape(n)} <small>{html.escape(v)}</small></th><td><span class="s {k}">{LABEL[k]}</span></td><td class="w">{t}</td></tr>' for i, n, v, k, t, _ in rows)
btn = '<button aria-pressed="true" data-f="">All ' + str(len(top)) + '</button>' + "".join(f'<button aria-pressed="false" data-f="{k}">{LABEL[k]} {cnt[k]}</button>' for k in LABEL if cnt[k])
lst = lambda c, m: "".join(f"<li><b>{html.escape(a)}</b> {b}</li>" for a, b in c.most_common() if b >= m)
open("index.html", "w", encoding="utf8").write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Does it work on Rattle?</title><style>
:root{{color-scheme:light dark;--bg:light-dark(#fbfaf7,#171816);--fg:light-dark(#20221f,#e9e8e2);--mut:light-dark(#5d615a,#a4a89f);--line:light-dark(#dddbd2,#343632);--ok:light-dark(#17653a,#7fd3a0);--no:light-dark(#a3301c,#f39a86);--dep:light-dark(#7a5200,#e5b95c)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}}main{{max-width:1080px;margin:auto;padding:40px 16px}}h1{{font-size:2rem;line-height:1.15;margin:0 0 8px}}h2{{font-size:1.1rem;margin:0 0 8px}}p{{max-width:68ch;margin:0 0 12px}}small,.n{{color:var(--mut);font-weight:400}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:32px;margin:32px 0}}ul{{margin:0;padding:0;list-style:none;columns:2}}li{{break-inside:avoid;font-variant-numeric:tabular-nums}}li b{{font-weight:500}}
.bar{{position:sticky;top:0;background:var(--bg);padding:12px 0;display:flex;flex-wrap:wrap;gap:8px;border-bottom:1px solid var(--line)}}input,button{{font:inherit;color:inherit;background:transparent;border:1px solid var(--line);border-radius:6px;padding:6px 12px;min-height:40px}}input{{flex:1 1 200px;min-width:0}}button{{cursor:pointer}}button[aria-pressed=true]{{background:var(--fg);color:var(--bg)}}:focus-visible{{outline:2px solid var(--ok);outline-offset:2px}}
table{{width:100%;border-collapse:collapse}}td,th{{text-align:left;vertical-align:top;padding:12px 12px 12px 0;border-bottom:1px solid var(--line)}}thead th{{font-size:.875rem;color:var(--mut);font-weight:500}}.n{{font-variant-numeric:tabular-nums;width:40px}}.s{{font-weight:600;white-space:nowrap}}.works,.compiles{{color:var(--ok)}}.own{{color:var(--no)}}.dep{{color:var(--dep)}}.empty{{color:var(--mut)}}code{{display:block;font-size:.8125rem;color:var(--mut);overflow-wrap:anywhere}}
a{{color:inherit}}details{{margin-top:8px}}summary{{cursor:pointer;font-weight:600}}details p{{margin:8px 0}}pre{{margin:0;padding:12px;border:1px solid var(--line);border-radius:6px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:.8125rem}}.w{{min-width:0;max-width:520px}}
@media(max-width:700px){{thead{{display:none}}tr{{display:block;padding:12px 0;border-bottom:1px solid var(--line)}}td,tbody th{{display:block;border:0;padding:2px 0}}.n{{display:none}}ul{{columns:1}}.bar{{position:static}}}}[hidden]{{display:none!important}}
</style></head><body><main><h1>Does it work on Rattle?</h1>
<p>The 100 most downloaded Rust libraries{f", plus {more} that people asked for" if more else ""}, each compiled with Anthropic's Rattle. <b>{cnt["works"]} work, {f'{cnt["compiles"]} compiled but not run yet, ' if cnt["compiles"] else ""}{cnt["own"]} don't compile, and {cnt["dep"]} need another library that doesn't.</b> The other {cnt["empty"]} are for Windows only.</p>
<p><small>"Works" means it compiled and passed a small test. No proofs were checked. Tested {day} with Rattle commit {T["rattle"]}, the default features and x86-64 Linux. Build scripts weren't run. Only the first problem is shown, so fixing it may reveal more. These are limits of a research preview, not faults in the libraries. Unofficial, not affiliated with Anthropic.</small></p>
<p>{len(FIX)} libraries have a tested workaround. <a href="{REPO}/blob/main/CONTRIBUTING.md">Add a workaround or a library</a>, or <a href="{REPO}/issues/new/choose">report a mistake</a>.</p>
<div class="two"><section><h2>What stops them</h2><ul>{lst(kinds,1)}</ul></section><section><h2>Libraries that hold back the most others</h2><ul>{lst(block,2)}</ul></section></div>
<div class="bar"><input type="search" id="q" aria-label="Search libraries or problems" placeholder="Search, for example serde or union">{btn}</div><p id="c" role="status"></p>
<table><thead><tr><th>Rank</th><th>Library</th><th>Result</th><th>Why</th></tr></thead><tbody>{body}</tbody></table></main><script>
const q=document.getElementById("q"),B=[...document.querySelectorAll("button")],R=[...document.querySelectorAll("tbody tr")];let f="";
function go(){{const s=q.value.trim().toLowerCase();let n=0;for(const r of R){{r.hidden=!((!f||r.dataset.k===f)&&r.textContent.toLowerCase().includes(s));n+=!r.hidden}}document.getElementById("c").textContent=n?`Showing ${{n}} of {len(top)}`:"No match. You can ask for a library to be added."}}
q.oninput=go;B.forEach(b=>b.onclick=()=>{{f=b.dataset.f;B.forEach(x=>x.setAttribute("aria-pressed",x===b));go()}});go()</script></body></html>''')
print(cnt, kinds, block.most_common(8), sep="\n")
for r in rows: print(r[0], r[1], r[3], re.sub("<[^>]+>", " ", r[4])[:170])
