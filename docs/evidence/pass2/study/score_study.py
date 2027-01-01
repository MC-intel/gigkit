"""Apply each saved study diff to a clean clone and run the hidden tests; print per-arm results."""
import glob, json, os, re, statistics as st, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
G = str(HERE.parents[3])
ARMS = {"A": (G, "5c890c6"), "B": (G, "5c890c6"), "C": (G, "8157ff7")}
base = Path(tempfile.mkdtemp())
rows = []
for arm, (root, commit) in ARMS.items():
    for f in sorted(glob.glob(f"{root}/.eval-artifacts/runs/study-{arm}*/H*.json")):
        f = Path(f)
        n, task = int(f.parent.name[len("study-") + 1:]), f.stem
        run = json.loads(f.read_text())
        clone = base / f"{arm}{n}-{task}"
        subprocess.run(["git", "clone", "-q", G, str(clone)], check=True)
        subprocess.run(["git", "-C", str(clone), "checkout", "-q", commit], check=True)
        diff = f.with_suffix(".diff.md")
        if diff.stat().st_size:
            subprocess.run(["git", "-C", str(clone), "apply", "--whitespace=nowarn", str(diff.resolve())], check=True)
        hidden = json.loads(subprocess.run([sys.executable, "-B", str(Path(G) / "eval/hidden/hidden_tests.py"), str(clone), task],
                                           capture_output=True, text=True, check=True).stdout)
        ev = f.with_suffix(".eval.md")
        text = ev.read_text() if ev.exists() else ""
        checks = re.search(r"(\d+)/(\d+) deterministic checks passed", text)
        total = re.search(r"rubric:aggregate: total (\d+)", text)
        rows.append({"arm": arm, "n": n, "task": task, "pass": hidden["pass"], "strict": hidden["strict"],
                     "seconds": float(run["duration_seconds"]), "usd": float(run["cost_usd"]),
                     "words": len(run["final_report"].split()),
                     "checks": f"{checks[1]}/{checks[2]}" if checks else None,
                     "failed": re.findall(r"^\[FAIL\] (\w+) ", text, re.M),
                     "score": int(total[1]) if total else None})
judged = {p.split("study-")[1][:-5]: sum(s.values()) for p, s, _ in json.load(open(HERE / "study-a-rubric.json"))}
rejudged = {("B", 3, "H3"): 14, ("B", 3, "H4"): 14}  # judge call failed during the study, repeated after
for r in rows:
    if r["arm"] == "A":
        r["score"] = judged[f'A{r["n"]}-{r["task"]}']
    r["score"] = r["score"] or rejudged.get((r["arm"], r["n"], r["task"]))
json.dump(rows, open(HERE / "study-results.json", "w"), indent=1)
for r in rows:
    print(r["arm"], r["task"], r["n"], "ok" if r["pass"] else "NOFIX", r["strict"], f'{r["seconds"]:.0f}s ${r["usd"]:.2f}', r["words"], "w", r["checks"], r["failed"], r["score"])
print()
for arm in ARMS:
    a = [r for r in rows if r["arm"] == arm]
    for label, sel in (("all", a), ("H1", [r for r in a if r["task"] == "H1"])):
        sc = [r["score"] for r in sel if r["score"]]
        print(arm, label, "runs", len(sel), "fixed", sum(r["pass"] for r in sel), "s med", round(st.median(r["seconds"] for r in sel)),
              "min/max", round(min(r["seconds"] for r in sel)), round(max(r["seconds"] for r in sel)),
              "usd mean", round(st.mean(r["usd"] for r in sel), 3), "words med", st.median(r["words"] for r in sel),
              "budget", sum(r["seconds"] <= 240 and r["usd"] <= .6 for r in sel), "score", round(st.mean(sc), 1) if sc else None,
              "strictH1", sum(bool(r["strict"]) for r in sel if r["task"] == "H1"))
