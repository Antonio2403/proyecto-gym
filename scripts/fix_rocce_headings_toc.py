# -*- coding: utf-8 -*-
"""Asigna outline Heading 1/2 morados y regenera el TOC del doc Rocce."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

DOCX = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.docx")
ODT = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.odt")
PURPLE = RGBColor(0x65, 0x09, 0x53)
FONT = "Times New Roman"


def ensure_heading_style(doc: Document, name: str, size_pt: int, outline: int):
    try:
        style = doc.styles[name]
    except KeyError:
        style = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = FONT
    style.font.size = Pt(size_pt)
    style.font.bold = True
    style.font.color.rgb = PURPLE
    # outline level (0-based in OOXML)
    pPr = style.element.get_or_add_pPr()
    # remove existing outlineLvl
    for old in pPr.findall(qn("w:outlineLvl")):
        pPr.remove(old)
    ol = OxmlElement("w:outlineLvl")
    ol.set(qn("w:val"), str(outline))
    pPr.append(ol)
    return style


def set_run_purple_bold(p, size=16):
    for r in p.runs:
        if not (r.text or "").strip() and len(p.runs) > 1:
            continue
        r.font.name = FONT
        rPr = r._element.get_or_add_rPr()
        rFonts = rPr.get_or_add_rFonts()
        rFonts.set(qn("w:eastAsia"), FONT)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = PURPLE


def main():
    doc = Document(str(DOCX))
    ensure_heading_style(doc, "Heading 1", 16, 0)
    ensure_heading_style(doc, "Heading 2", 13, 1)

    n1 = n2 = 0
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        if re.match(r"^\d+\.\d+\. ", t):
            p.style = "Heading 2"
            set_run_purple_bold(p, size=13)
            n2 += 1
        elif re.match(r"^\d+\. ", t) and not re.match(r"^\d+\.\d+", t):
            # evitar listas negras numeradas no-moradas
            is_purple = False
            for r in p.runs:
                try:
                    if r.font.color and r.font.color.rgb and str(r.font.color.rgb).upper() == "650953":
                        is_purple = True
                except Exception:
                    pass
            if is_purple or any(
                k in t for k in ("¿De qué", "Actores", "Funciones", "Recursos", "Entidades", "Roles", "Guía", "GitHub", "Participación", "Presupuesto", "Base de datos", "Viabilidad", "Objetivos", "Financiación", "Control de calidad", "Secuenciación", "Procedimiento", "Indicadores", "Gestión", "Emails", "Obligaciones", "Características", "Ayudas", "Guion", "Requisitos", "relacionar")
            ):
                p.style = "Heading 1"
                set_run_purple_bold(p, size=16)
                n1 += 1

    # Limpiar TOC roto y recrear
    # Borrar párrafo "No se encontraron entradas..."
    for p in list(doc.paragraphs):
        t = p.text.strip()
        if "No se encontraron entradas" in t or "Actualice el índice" in t:
            el = p._element
            parent = el.getparent()
            if parent is not None:
                parent.remove(el)

    idx = None
    for p in doc.paragraphs:
        if p.text.strip() == "Índice":
            idx = p
            break
    if idx is None:
        raise SystemExit("No Índice")

    # insert TOC field
    new_el = OxmlElement("w:p")
    idx._element.addnext(new_el)
    from docx.text.paragraph import Paragraph

    np = Paragraph(new_el, idx._parent)
    run = np.add_run()
    r = run._r
    fc1 = OxmlElement("w:fldChar")
    fc1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '
    fc2 = OxmlElement("w:fldChar")
    fc2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = " "
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    r.append(fc1)
    r.append(instr)
    r.append(fc2)
    r.append(t)
    r.append(fc3)

    doc.save(str(DOCX))
    print(f"H1={n1} H2={n2} saved")

    ps = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$d = $word.Documents.Open('{DOCX}')
$d.Repaginate()
foreach ($toc in $d.TablesOfContents) {{ $toc.Update() }}
$null = $d.Fields.Update()
$d.Repaginate()
foreach ($toc in $d.TablesOfContents) {{ $toc.Update() }}
$d.Save()
try {{ $d.SaveAs([ref]'{ODT}', [ref]15); Write-Output 'ODT_OK' }} catch {{ Write-Output $_.Exception.Message }}
$d.Close(); $word.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        print(r.stderr)

    doc2 = Document(str(DOCX))
    toc = [p.text.strip() for p in doc2.paragraphs if p.style and str(p.style.name).startswith("toc")]
    print("TOC entries", len(toc))
    for t in toc[:8]:
        print(" ", t[:90])
    print(" ...")
    for t in toc[-6:]:
        print(" ", t[:90])


if __name__ == "__main__":
    main()
