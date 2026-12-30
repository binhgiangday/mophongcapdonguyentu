"""Verify that the compiled report matches the current data export."""
import csv
import json
import subprocess

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(ROOT/"scripts"))
from evidence import readiness
REPORT = ROOT/"report"
PDF = REPORT/"report.pdf"
text = subprocess.check_output(["pdftotext", "-layout", str(PDF), "-"], text=True)
log = (REPORT/"report.log").read_text()
manifest=json.loads((ROOT/"manifest.json").read_text())
expected="INCOMPLETE" if readiness(manifest) else "COMPLETE"
assert f"progress report     {expected}" in text or expected in text.splitlines()[0]
assert all(key in text for key in ("Abstract", "Introduction", "Methods", "Validation",
                                   "Results", "Discussion", "Limitations", "Conclusions",
                                   "References", "Reproduction"))
assert all(key in text for key in ("D00", "D15", "D25", "D35"))
mesh=ROOT/"data"/"D35-mesh.csv"
if mesh.exists():
    with mesh.open() as stream:
        reference=next(r for r in csv.DictReader(stream) if r["step"]=="0" and r["probe_A"]=="3.3")
    if reference["central_nm3"]:
        assert f'{float(reference["central_nm3"]):.3f}' in text
assert not any(flag in log for flag in ("Overfull", "undefined", "Citation", "Missing character"))
assert "pilot" not in text.lower(), "Historical pilot values must stay outside this report"
pages = [p.strip() for p in text.split("\f") if p.strip()]
assert len(pages) >= 5
for idx,page in enumerate(pages,1):
    assert page.splitlines()[-1].strip()==str(idx)
print(f"PASS PDF text, page numbering, references and measured D35 initial void, {len(pages)} pages")

if expected=="COMPLETE":
    with (ROOT/"data/mechanics.csv").open() as f:
        cases=list(csv.DictReader(f))
    assert len(cases)==4
    for row in cases:
        assert row["status"]=="complete" and int(row["last_step"])==200000
        for key in ("E_GPa","first_peak_GPa","UTS_GPa","reduction_pct_E_GPa","reduction_pct_UTS_GPa"):
            assert f'{float(row[key]):.3f}' in text, (row["case"],key)
    with (ROOT/"data/void-growth.csv").open() as f:
        for row in csv.DictReader(f):
            if row["case"]!="D00":
                for key in ("V0_nm3","max_V_V0","V_V0_at_20pct"):
                    assert f'{float(row[key]):.3f}' in text, (row["case"],key)
    assert json.loads((REPORT/"pending.json").read_text())==[]
    print("PASS four complete curves and reported moduli, stress peaks, reductions and volume ratios")
