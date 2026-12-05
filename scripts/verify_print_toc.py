# -*- coding: utf-8 -*-
"""Actualiza TOC + campos en Word y verifica títulos vs índice."""
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"


def titles_from_doc(path: Path):
    doc = Document(str(path))
    heads = []
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st in ("Heading 1", "Heading 2") and t:
            heads.append(t)
    toc = []
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st.startswith("toc") and t:
            title = t.rsplit("\t", 1)[0].strip() if "\t" in t else t
            page = t.rsplit("\t", 1)[1].strip() if "\t" in t else "?"
            toc.append((title, page))
    return heads, toc


def update_with_word(path: Path) -> None:
    import time

    # PowerShell COM is more reliable here than pywin32 in this env
    ps = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$path = '{path.resolve()}'
$doc = $word.Documents.Open($path)
# Forzar recálculo de layout/páginas
$doc.Repaginate()
foreach ($toc in $doc.TablesOfContents) {{
  $toc.Update()
}}
$null = $doc.Fields.Update()
# Segunda pasada por si el TOC cambió de longitud
$doc.Repaginate()
foreach ($toc in $doc.TablesOfContents) {{
  $toc.Update()
}}
$doc.Save()
$doc.Close()
$word.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
Write-Output 'OK'
"""
    import subprocess

    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
    )
    if r.returncode != 0:
        raise SystemExit(r.stderr or r.stdout or "Word COM failed")
    print(r.stdout.strip())
    time.sleep(0.3)


def main():
    update_with_word(DOC)
    heads, toc = titles_from_doc(DOC)
    print(f"Headings: {len(heads)} | TOC: {len(toc)}")

    orphans = [t for t, _ in toc if t not in heads]
    missing = [h for h in heads if h not in {t for t, _ in toc}]
    bad_pages = [(t, p) for t, p in toc if not str(p).isdigit()]

    ok = True
    if orphans:
        ok = False
        print("ERROR TOC sin heading:", orphans)
    if missing:
        ok = False
        print("ERROR heading sin TOC:", missing)
    if bad_pages:
        ok = False
        print("ERROR páginas no numéricas:", bad_pages)
    if len(heads) != len(toc):
        ok = False
        print("ERROR conteo distinto")

    # Páginas monótonas no estrictas (landscape puede repetir), pero no decrecientes fuertes
    pages = [int(p) for _, p in toc if str(p).isdigit()]
    if pages and pages[0] != 1:
        print("AVISO: primera entrada TOC no es página 1 ->", pages[0], toc[0])
    drops = [(toc[i][0], pages[i - 1], pages[i]) for i in range(1, len(pages)) if pages[i] + 2 < pages[i - 1]]
    if drops:
        print("AVISO saltos raros de página:", drops[:5])

    print("--- TOC inicio ---")
    for t, p in toc[:8]:
        print(f"{p:>4}  {t}")
    print("--- TOC final ---")
    for t, p in toc[-8:]:
        print(f"{p:>4}  {t}")

    shutil.copy2(DOC, DOC_CU)
    if ok and not orphans and not missing and not bad_pages:
        print("PRINT-READY: índice alineado con encabezados y páginas actualizadas.")
    else:
        raise SystemExit("PRINT-NOT-READY")


if __name__ == "__main__":
    main()
