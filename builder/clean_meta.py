#!/usr/bin/env python3
"""Normalize PDF metadata before hand-over: Author = your name, plain Title, no tool stamps.
Usage: python3 builder/clean_meta.py packets/<date>/<role>/*.pdf
"""
import sys
import pikepdf
from profile import NAME

for path in sys.argv[1:]:
    kind = "Cover Letter" if "cover" in path.lower() else "Resume"
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        if "/Metadata" in pdf.Root:
            del pdf.Root["/Metadata"]
        for k in list(pdf.docinfo.keys()):
            del pdf.docinfo[k]
        pdf.docinfo["/Author"] = NAME
        pdf.docinfo["/Title"] = f"{NAME} {kind}"
        pdf.save(path)
    print(f"cleaned {path.split('/')[-1]} | {NAME} {kind}")
