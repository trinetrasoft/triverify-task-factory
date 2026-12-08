"""Build the TriVerify live prototype site (GitHub Pages) from output/.

Usage: python scripts/build_site.py [out_dir]   (default: site/)
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "site")
REPO = "trinetrasoft/triverify-task-factory"


def read(p):
    try:
        return p.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def main():
    o = ROOT / "output"
    report = json.loads(read(o / "report.json"))
    baseline = report["baseline"]
    tasks = []
    for t in report["tasks"]:
        tid = t["id"]
        d = o / "tasks" / tid
        v = json.loads(read(o / "validation" / f"{tid}.json"))
        h = json.loads(read(o / "harbor" / f"{tid}.json") or "{}")
        feat = next((d / "tests" / "feature").glob("*.py"), None)
        tasks.append({
            "id": tid,
            "title": t.get("title", tid),
            "axis": t.get("axis", ""),
            "difficulty": t.get("difficulty", ""),
            "passed": t.get("passed", False),
            "instruction": read(d / "instruction.md"),
            "task_toml": read(d / "task.toml"),
            "dockerfile": read(d / "environment" / "Dockerfile"),
            "patch": read(d / "solution" / "solution.patch"),
            "tests": read(feat) if feat else "",
            "test_sh": read(d / "tests" / "test.sh"),
            "gates": v.get("gates", {}),
            "f2p": v.get("fail_to_pass", []),
            "nop": v.get("nop", {}),
            "oracle": v.get("oracle", []),
            "mutation": v.get("mutation", {}),
            "touched": v.get("touched_symbols", []),
            "seconds": v.get("seconds"),
            "round": v.get("round", 0),
            "harbor": {
                "lint_findings": len(((h.get("lint") or {}).get("findings")) or []),
                "lint_exit": (h.get("lint") or {}).get("exit_code"),
                "nop": (h.get("nop") or {}).get("reward"),
                "oracle": (h.get("oracle") or {}).get("reward"),
                "nop_cmd": (h.get("nop") or {}).get("command", "").replace("/home/runner/work/triverify-task-factory/triverify-task-factory/", ""),
                "oracle_cmd": (h.get("oracle") or {}).get("command", "").replace("/home/runner/work/triverify-task-factory/triverify-task-factory/", ""),
                "nop_tail": (h.get("nop") or {}).get("stdout_tail", ""),
                "oracle_tail": (h.get("oracle") or {}).get("stdout_tail", ""),
            },
        })
    data = {
        "repo": REPO,
        "generated_at": report["generated_at"],
        "target": report["target"],
        "model": report.get("model"),
        "provider": report.get("provider"),
        "harbor_version": report.get("harbor_version"),
        "baseline": {k: (len(v) if isinstance(v, list) else v) for k, v in baseline.items()},
        "diversity": report["diversity"],
        "all_passed": report["all_passed"],
        "tasks": tasks,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    tpl = read(ROOT / "scripts" / "site_template.html")
    blob = json.dumps(data).replace("</", "<\\/")
    (OUT / "index.html").write_text(tpl.replace("/*__DATA__*/null", blob), encoding="utf-8")
    (OUT / "data.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    logo = ROOT / "docs" / "trinetra-logo.png"
    if logo.exists():
        (OUT / "trinetra-logo.png").write_bytes(logo.read_bytes())
    (OUT / ".nojekyll").write_text("")
    print("built", OUT / "index.html", f"{len(tasks)} tasks")


if __name__ == "__main__":
    main()
