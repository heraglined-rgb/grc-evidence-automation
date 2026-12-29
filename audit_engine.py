"""Synthetic GRC lab. No live systems or customer information."""
import argparse
import csv
import hashlib
import html
import json
from collections import Counter
from datetime import date
from pathlib import Path

ENTITIES = ("Example Payments", "Example Marketplace")
ROOT = Path(__file__).resolve().parent

def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))

def assess(control, evidence, as_of):
    if evidence is None:
        return "MISSING", "Required evidence was not supplied"
    try:
        age = (as_of - date.fromisoformat(evidence["date"])).days
        if age < 0:
            return "INVALID", "Evidence date is after the assessment"
        if type(evidence["result"]) is not bool or not evidence["artifact_id"]:
            return "INVALID", "Invalid test result or missing artifact ID"
    except (ValueError, TypeError, KeyError):
        return "INVALID", "Invalid evidence record"
    if not evidence["result"]:
        return "FAILED", "Evidence indicates the test failed"
    if age > int(control["max_age_days"]):
        return "STALE", f"Evidence is {age} days old"
    return "PASS", f"Evidence is current ({age} days) and test passed"

def run(data, out, as_of):
    controls = read_csv(data / "controls.csv")
    mappings = read_csv(data / "crosswalk.csv")
    ai = read_csv(data / "ai_inventory.csv")
    evidence = json.loads((data / "evidence.json").read_text(encoding="utf-8"))
    index = {}
    for record in evidence:
        key = (record["entity"], record["key"])
        if key in index:
            raise ValueError(f"Duplicate evidence key: {key}")
        index[key] = record
    ids = {c["control_id"] for c in controls}
    if len(ids) != len(controls) or any(m["control_id"] not in ids for m in mappings):
        raise ValueError("Invalid control catalog or crosswalk")
    results = []
    for entity in ENTITIES:
        for c in controls:
            record = index.get((entity, c["evidence_key"]))
            status, reason = assess(c, record, as_of)
            digest = hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":")).encode()).hexdigest() if record else ""
            results.append(dict(entity=entity, control_id=c["control_id"], control_name=c["control_name"],
                                status=status, reason=reason, risk=c["risk"], owner=c["owner"],
                                artifact_id=record.get("artifact_id", "") if record else "",
                                evidence_date=record.get("date", "") if record else "",
                                record_sha256=digest, remediation=c["remediation"] if status != "PASS" else ""))
    out.mkdir(parents=True, exist_ok=True)
    def write_csv(name, rows, fields):
        with (out / name).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    fields = list(results[0])
    write_csv("control_results.csv", results, fields)
    gaps = sorted((r for r in results if r["status"] != "PASS"), key=lambda r: (r["risk"] != "High", r["entity"], r["control_id"]))
    write_csv("remediation_queue.csv", gaps, fields)
    counts = Counter(r["status"] for r in results)
    summary = dict(as_of=as_of.isoformat(), tests=len(results), passing=counts["PASS"],
                   gap_count=len(gaps), status_counts=dict(counts), pass_rate=round(100*counts["PASS"]/len(results),1))
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    e = lambda x: html.escape(str(x))
    def table(headers, rows):
        return "<div class='scroll'><table><thead><tr>"+"".join(f"<th>{e(h)}</th>" for h in headers)+"</tr></thead><tbody>"+"".join("<tr>"+"".join(f"<td>{e(v)}</td>" for v in row)+"</tr>" for row in rows)+"</tbody></table></div>"
    cards = "".join(f"<div class='metric'><small>{e(k)}</small><strong>{e(v)}</strong></div>" for k,v in [
        ("Control tests", len(results)),("Passing", counts["PASS"]),("Open gaps", len(gaps)),("Pass rate", str(summary["pass_rate"])+"%")])
    bars = "".join(f"<div class='bar-row'><span>{e(s)}</span><div class='track'><i class='{e(s.lower())}' style='width:{100*counts[s]/len(results):.2f}%'></i></div><b>{counts[s]}</b></div>" for s in ["PASS","FAILED","STALE","MISSING","INVALID"])
    by_entity = table(["Entity","Passing tests","Test count","Open gaps"], [[entity,sum(r["status"]=="PASS" and r["entity"]==entity for r in results),len(controls),sum(r["entity"]==entity for r in gaps)] for entity in ENTITIES])
    gap_table = table(["Entity","Control","Status","Risk","Owner","Corrective action"], [[r[k] for k in ["entity","control_name","status","risk","owner","remediation"]] for r in gaps])
    crosswalk = table(["Common control","Framework","Illustrative theme"], [[m[k] for k in ["control_id","framework","theme"]] for m in mappings])
    ai_table = table(["System","Entity","Use case","Owner","Data","Risk","Assessment","Approved"], [list(row.values()) for row in ai])
    css = """*{box-sizing:border-box}body{margin:0;background:#edf2f6;color:#182b3a;font:15px/1.55 system-ui,sans-serif}main{max-width:1160px;margin:auto;padding:36px 24px 60px}header{background:#142d3c;color:white;padding:32px;border-radius:16px}h1{font-size:36px;line-height:1.1;margin:6px 0 12px}header p{color:#c7d8df;margin:0}small{color:#526d7e;font-size:13px}header small{color:#a9cbca;letter-spacing:.12em;text-transform:uppercase}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}.metric,section{background:white;border:1px solid #d8e2e9;border-radius:12px;padding:18px}.metric strong{display:block;font-size:35px;color:#123b4b}section{margin:14px 0}h2{font-size:20px;margin:0 0 14px}.bar-row{display:grid;grid-template-columns:86px 1fr 30px;align-items:center;gap:12px;margin:10px 0}.track{height:14px;background:#edf2f5;border-radius:9px;overflow:hidden}.track i{display:block;height:100%;background:#c78a2b;border-radius:9px}.track i.pass{background:#268477}.track i.failed,.track i.invalid{background:#a64242}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}th{text-align:left;color:#466273;background:#f1f5f7}th,td{padding:11px;border-bottom:1px solid #e4eaed;vertical-align:top}footer{color:#526d7e;font-size:13px}a{color:#136e73}@media(max-width:650px){.cards{grid-template-columns:repeat(2,1fr)}h1{font-size:27px}main{padding:14px}}"""
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GRC Evidence & Assurance Lab</title><style>{css}</style></head><body><main><header><small>Independent cybersecurity lab · synthetic data</small><h1>GRC Evidence & Assurance</h1><p>Multi-entity common controls, evidence validation, remediation and AI risk inventory · Assessment date: {e(as_of)}</p></header><div class="cards">{cards}</div><section><h2>Control test outcomes</h2>{bars}</section><section><h2>Entity comparison</h2>{by_entity}</section><section><h2>Remediation priorities</h2>{gap_table}</section><section><h2>AI system inventory</h2>{ai_table}</section><section><h2>Illustrative crosswalk</h2><p>Theme-level examples only; not normative clause mappings or a certification determination.</p>{crosswalk}</section><footer>Evidence and entities are fictional. Passing tests reflect this lab's rules, not real compliance. SHA-256 digests fingerprint sample records; they do not establish evidence authenticity. <a href="control_results.csv">Control results</a> · <a href="remediation_queue.csv">Remediation CSV</a> · <a href="summary.json">Summary JSON</a></footer></main></body></html>"""
    (out/"index.html").write_text(page, encoding="utf-8")
    return summary

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=ROOT)
    p.add_argument("--out", type=Path, default=ROOT)
    p.add_argument("--as-of", type=date.fromisoformat, default=date(2026,12,28))
    a = p.parse_args()
    print(json.dumps(run(a.data, a.out, a.as_of), indent=2))
