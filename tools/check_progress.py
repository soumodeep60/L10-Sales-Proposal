"""Day-wise progress tracker. Runs the same automated checks the evaluator runs at 5:25 pm.

Run from the repo root:
    python tools/check_progress.py --day 2        # one day
    python tools/check_progress.py                # every unlocked day
Writes progress/status.json (shown on the React Progress page) and progress/PROGRESS.md.
A day is unlocked when its tests folder exists (agent-service/tests/dayN), i.e. after you merge the dayN branch.
"""
import argparse
import csv
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SECRET_PATTERNS = [r"sk-[A-Za-z0-9]{20,}", r"(?i)api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9]{16,}['\"]"]
SKIP_DIRS = {"node_modules", ".git", "dist", "__pycache__", ".venv", "venv", ".pytest_cache"}


def run_pytest(day):
    folder = ROOT / "agent-service" / "tests" / f"day{day}"
    xml_path = Path(tempfile.mkdtemp()) / "pytest.xml"
    subprocess.run([sys.executable, "-m", "pytest", str(folder), "-q", f"--junitxml={xml_path}"],
                   cwd=ROOT / "agent-service", capture_output=True, text=True)
    results = {}
    if xml_path.exists():
        for case in ET.parse(xml_path).getroot().iter("testcase"):
            failed = any(child.tag in ("failure", "error") for child in case)
            results[case.get("name")] = not failed
    return results


def run_js(folder, cmd):
    out = Path(tempfile.mkdtemp()) / "results.json"
    if not (ROOT / folder / "node_modules").exists():
        return {}
    subprocess.run(cmd + [f"--outputFile={out}"], cwd=ROOT / folder, capture_output=True, text=True, shell=False)
    results = {}
    if out.exists():
        data = json.loads(out.read_text(encoding="utf-8"))
        for suite in data.get("testResults", []):
            for t in suite.get("assertionResults", []):
                results[t.get("title")] = t.get("status") == "passed"
    return results


def check_one(how, ctx):
    t = how.get("type") if how else None
    if t == "pytest":
        return ("pass" if ctx["pytest"].get(how["test"]) else "fail"), ""
    if t == "jest":
        ok = ctx["jest"].get(how["test"])
        return ("pass" if ok else "fail"), ("" if ctx["jest"] else "run npm install in api/")
    if t == "vitest":
        ok = ctx["vitest"].get(how["test"])
        return ("pass" if ok else "fail"), ("" if ctx["vitest"] else "run npm install in web/")
    if t == "csv_rows":
        p = ROOT / how["path"]
        if not p.exists():
            return "fail", f"missing {how['path']}: run python -m app.compare in agent-service/"
        with open(p, encoding="utf-8") as f:
            n = sum(1 for _ in csv.DictReader(f))
        return ("pass" if n == how["rows"] else "fail"), f"{n} rows"
    if t == "note":
        p = ROOT / how["path"]
        if not p.exists():
            return "todo", f"missing {how['path']}"
        text = p.read_text(encoding="utf-8").lower()
        if "status: template" in text:
            return "todo", "fill in the template and remove the STATUS: TEMPLATE line"
        missing = [w for w in how["must_include"] if w not in text]
        has_numbers = bool(re.search(r"\d+(\.\d+)?\s*(%|ms|usd|\$)", text))
        if missing or not has_numbers:
            return "todo", "add: " + ", ".join(missing + ([] if has_numbers else ["numbers with units"]))
        return "review", "ready for the evaluator"
    if t == "no_secrets":
        hits = []
        for path in ROOT.rglob("*"):
            if path.is_dir() or any(part in SKIP_DIRS for part in path.parts) or path.name.startswith(".env"):
                continue
            if path.suffix not in {".py", ".js", ".jsx", ".ts", ".json", ".yaml", ".yml", ".md"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if any(re.search(p, text) for p in SECRET_PATTERNS):
                hits.append(str(path.relative_to(ROOT)))
        return ("review" if not hits else "fail"), ("no keys found" if not hits else "possible key in " + ", ".join(hits[:3]))
    return "pending", "arrives with this day's branch"


def evaluate_day(day_cfg):
    day = day_cfg["day"]
    if not (ROOT / "agent-service" / "tests" / f"day{day}").exists():
        return {"day": day, "title": day_cfg["title"], "status": "locked", "checks": [],
                "auto_points": 0, "auto_max": 0, "review_max": 0}
    ctx = {"pytest": run_pytest(day),
           "jest": run_js("api", ["npx", "jest", "--runInBand", "--json", f"test/day{day}"]),
           "vitest": run_js("web", ["npx", "vitest", "run", "--reporter=json", f"src/__tests__/day{day}"])}
    checks, auto_points = [], 0
    for c in day_cfg["checks"]:
        status, note = check_one(c.get("how"), ctx)
        if c["kind"] == "automated" and status == "pass":
            auto_points += 2
        checks.append({"n": c["n"], "kind": c["kind"], "check": c["check"], "status": status, "note": note})
    auto_max = 2 * sum(1 for c in day_cfg["checks"] if c["kind"] == "automated")
    review_max = 2 * sum(1 for c in day_cfg["checks"] if c["kind"] == "reviewer")
    return {"day": day, "title": day_cfg["title"], "status": "open", "checks": checks,
            "auto_points": auto_points, "auto_max": auto_max, "review_max": review_max}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int, help="check one day only")
    args = ap.parse_args()
    cfg = yaml.safe_load((ROOT / "progress" / "checks.yaml").read_text(encoding="utf-8"))
    days = [d for d in cfg["days"] if args.day is None or d["day"] == args.day]
    result = {"generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"), "days": [evaluate_day(d) for d in days]}
    (ROOT / "progress" / "status.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = [f"# Progress (checked {result['generated_at']})", ""]
    for d in result["days"]:
        if d["status"] == "locked":
            lines.append(f"## Day {d['day']} - {d['title']}: locked (merge the day{d['day']} branch)\n")
            continue
        lines += [f"## Day {d['day']} - {d['title']}: {d['auto_points']}/{d['auto_max']} automated points "
                  f"(reviewer adds up to {d['review_max']})", "", "| # | Check | Kind | Status | Note |",
                  "| --- | --- | --- | --- | --- |"]
        lines += [f"| {c['n']} | {c['check']} | {c['kind']} | {c['status']} | {c['note']} |" for c in d["checks"]]
        lines.append("")
    (ROOT / "progress" / "PROGRESS.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
