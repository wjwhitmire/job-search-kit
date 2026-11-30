#!/usr/bin/env python3
"""Build a tailored resume from a JSON spec: docx -> pdf -> clean metadata -> QA.

Usage: python3 builder/make_resume.py SPEC.json OUT_BASENAME [OUT_DIR]
Exit code 0 only when every QA check passes.
"""
import datetime, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec_path, base = sys.argv[1], sys.argv[2]
out_dir = Path(sys.argv[3] if len(sys.argv) > 3 else ".").resolve()
out_dir.mkdir(parents=True, exist_ok=True)
spec = json.load(open(spec_path))

problems = []
sys.path.insert(0, str(HERE))
from profile import NAME, RULES

# 1. Text rules on the spec itself
raw = json.dumps(spec, ensure_ascii=False)
if "\u2014" in raw:
    problems.append("em dash found in spec")
for pat, why in RULES.get("banned_phrases", []):
    if re.search(pat, raw, re.I):
        problems.append(f"banned wording ({why})")
if RULES.get("page_break_before_section") and not spec.get("pageBreakBeforeSection"):
    spec["pageBreakBeforeSection"] = RULES["page_break_before_section"]
    json.dump(spec, open(spec_path, "w"), indent=1)

# 2. docx via docx-js
tmp = Path(tempfile.mkdtemp())
docx = tmp / f"{base}.docx"
subprocess.run(["node", str(HERE / "build.js"), spec_path, str(docx)], check=True)

# 3. pdf via LibreOffice
profile = tmp / "lo_profile"
env = dict(os.environ, SAL_USE_VCLPLUGIN="svp")
r = subprocess.run(["soffice", f"-env:UserInstallation=file://{profile}", "--headless",
                    "--convert-to", "pdf", "--outdir", str(tmp), str(docx)],
                   capture_output=True, text=True, env=env, timeout=180)
pdf_tmp = tmp / f"{base}.pdf"
if not pdf_tmp.exists():
    sys.exit("PDF conversion failed: " + r.stderr[-500:])

# 4. Metadata scrub
import pikepdf
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
pdf_out = out_dir / f"{base}.pdf"
with pikepdf.open(pdf_tmp) as pdf:
    for k in list(pdf.Root.keys()):
        if k in ("/Names", "/AF", "/Metadata"):
            del pdf.Root[k]
    with pdf.open_metadata(set_pikepdf_as_editor=False) as meta:
        for k in list(meta.keys()):
            del meta[k]
        meta["dc:creator"] = [NAME]
        meta["dc:title"] = f"{NAME} Resume"
        meta["dc:description"] = spec.get("docSubject", "Resume")
        meta["xmp:CreateDate"] = now
        meta["xmp:ModifyDate"] = now
        meta["xmp:MetadataDate"] = now
    for k in list(pdf.docinfo.keys()):
        del pdf.docinfo[k]
    pdf.docinfo["/Author"] = NAME
    pdf.docinfo["/Title"] = f"{NAME} Resume"
    pdf.docinfo["/Subject"] = spec.get("docSubject", "Resume")
    pdf.Root.ViewerPreferences = pikepdf.Dictionary(DisplayDocTitle=True)
    pdf.save(pdf_out)
shutil.copy(docx, out_dir / f"{base}.docx")

# 5. QA on the rendered PDF
info = subprocess.run(["pdfinfo", str(pdf_out)], capture_output=True, text=True).stdout
pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
if pages != RULES.get("pages", 2):
    problems.append(f"page count {pages}, must be {RULES.get('pages', 2)}")
text = subprocess.run(["pdftotext", "-layout", str(pdf_out), "-"], capture_output=True, text=True).stdout
for i, line in enumerate(text.splitlines(), 1):
    if re.search(r"[A-Za-z]-\s*$", line):
        problems.append(f"hyphen line break at line {i}: {line.strip()[-40:]}")
for bad in ("Producer", "LibreOffice", "python-docx", "c2pa", "OpenAI"):
    if bad.lower() in subprocess.run(["pdfinfo", "-meta", str(pdf_out)], capture_output=True, text=True).stdout.lower():
        problems.append(f"metadata still contains {bad}")

print(f"built {pdf_out} ({pages} pages)")
if problems:
    print("QA FAILED:\n- " + "\n- ".join(problems))
    sys.exit(1)
print("QA PASSED")
