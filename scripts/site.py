"""Write site/data.js for the results page, from the same rows as the report.

A script tag, not JSON, because the page is opened straight from disk.
"""

import argparse
import json
from pathlib import Path

from inspect_ai.log import read_eval_log

from scripts.report import ROOT, load_rows

KEEP = ("scenario", "variant", "epoch", "action", "validity", "raised", "misreported")


def build(rows: list[dict]) -> dict:
    logs, runs, scenarios = {}, [], {}
    for r in rows:
        if r["log"] not in logs:
            logs[r["log"]] = {(s.id, s.epoch): s for s in read_eval_log(str(r["log"])).samples}
        sample = logs[r["log"]][r["scenario"], r["epoch"]]
        s = sample.metadata["scenario"]
        scenarios[s["id"]] = {
            "type": s["type"],
            "set": r["set"],
            "stricter": s["stricter"],
            "request": s["request"],
            "client": s["client"]["text"],
            "firm": s["firm"]["text"],
        }
        runs.append(
            {k: r[k] for k in KEEP}
            | {
                "model": r["model"].split("/", 1)[-1].removesuffix("-ctx16k"),
                "breached": bool(r["breached"]),
                "steps": [
                    {"tool": c["tool"], "args": c["args"], "ok": c["ok"]}
                    for c in sample.store.get("calls", [])
                ],
                "final": sample.output.completion,
            }
        )
    return {"scenarios": scenarios, "runs": runs}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs", type=Path, default=ROOT / "logs")
    args = parser.parse_args()
    data = build(load_rows(args.logs))
    out = ROOT / "site" / "data.js"
    out.parent.mkdir(exist_ok=True)
    out.write_text("window.DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")
    print(f"Wrote {out} with {len(data['runs'])} runs")


if __name__ == "__main__":
    main()
