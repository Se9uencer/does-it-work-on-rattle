"""Print, as Markdown, how table.json differs from the committed one."""
import json, subprocess
old = json.loads(subprocess.run(["git", "show", "HEAD:table.json"], capture_output=True, check=True).stdout)["crates"]; new = json.load(open("table.json"))["crates"]
rows = [f"| {n} | {old.get(n, {}).get('status', 'not listed')} | {new.get(n, {}).get('status', 'removed')} |" for n in sorted(old | new) if old.get(n, {}).get("status") != new.get(n, {}).get("status")]
print("## What changed\n\n" + ("| Library | Before | Now |\n|---|---|---|\n" + "\n".join(rows) if rows else "Every result is the same as before."))
