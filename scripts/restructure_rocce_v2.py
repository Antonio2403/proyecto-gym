# -*- coding: utf-8 -*-
"""
Reestructura Rocce desde el DOCX convertido del ODT.
- Morado #650953 en portada y títulos
- Outline levels reales para TOC
- Índice automático
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

SRC = Path(r"C:\Users\anton\Downloads\proyecto_rocce_remake.docx")
OUT = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.docx")
ODT = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.odt")

PURPLE = RGBColor(0x65, 0x09, 0x53)
BLACK = RGBColor(0, 0, 0)
FONT = "Times New Roman"

TITLE_FIXES = {
    "INDICE": "Índice",
    "¿De que va la pagina web?": "¿De qué va la página web?",
    "Ayuda o subvenciones": "Ayudas o subvenciones",
    "Guia de implementación": "Guía de implementación",
    "Emails automaticos": "Emails automáticos",
    "GANTT": "Gantt",
    "PRESUPUESTO": "Presupuesto",
    "Caso de secuencia de escribir un comentario": "Caso de secuencia: escribir un comentario",
    "Caso de secuencia de deshabilitar una actividad": "Caso de secuencia: deshabilitar una actividad",
    "Caso de secuencia para escribir un comentario": "Caso de secuencia: escribir un comentario",
    "Caso de secuencia para deshabilitar una actividad": "Caso de secuencia: deshabilitar una actividad",
    "Configuración de la Base de datos": "Configuración de la base de datos",
}

H2_PREFIXES = (
    "caso de uso",
    "caso de clase",
    "caso de secuencia",
    "configuración de la base de datos",
    "configuración del servidor de hosting",
    "configuración del servicio smtp",
)


def is_purple(p: Paragraph) -> bool:
    for r in p.runs:
        try:
            if r.font.color and r.font.color.rgb and str(r.font.color.rgb).upper() == "650953":
                return True
        except Exception:
            pass
    return False


def clean_title(t: str) -> str:
    return TITLE_FIXES.get(t.strip(), t.strip())


def set_outline(paragraph: Paragraph, level: int | None):
    """level 0=H1, 1=H2; None=quita outline."""
    pPr = paragraph._element.get_or_add_pPr()
    for old in pPr.findall(qn("w:outlineLvl")):
        pPr.remove(old)
    if level is None:
        return
    ol = OxmlElement("w:outlineLvl")
    ol.set(qn("w:val"), str(level))
    pPr.append(ol)


def rewrite(p: Paragraph, text: str, *, size=12, bold=False, color=BLACK, align=None):
    for r in p.runs:
        r.text = ""
    if p.runs:
        p.runs[0].text = text
        run = p.runs[0]
    else:
        run = p.add_run(text)
    run.font.name = FONT
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    if align is not None:
        p.alignment = align


def delete_paragraph(p: Paragraph):
    el = p._element
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def insert_toc_after(paragraph: Paragraph):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    run = np.add_run()
    r = run._r
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = " "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    r.append(begin)
    r.append(instr)
    r.append(sep)
    r.append(t)
    r.append(end)
    return np


def is_h2_title(title: str) -> bool:
    low = title.lower()
    return any(low.startswith(p) for p in H2_PREFIXES)


def main():
    shutil.copy2(SRC, OUT)
    doc = Document(str(OUT))

    for sec in doc.sections:
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(3.0)
        sec.right_margin = Cm(2.5)

    # --- portada + detectar índice manual ---
    idx_para = None
    manual = []
    body_start = None
    seen_toc_titles = []

    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if not t:
            continue
        if t == "PARQUE NACIONAL ROCCE":
            rewrite(p, t, size=28, bold=True, color=PURPLE, align=WD_ALIGN_PARAGRAPH.CENTER)
            continue
        if t.upper().startswith("AARÓN") or t.upper().startswith("AARON"):
            rewrite(p, t, size=16, bold=True, color=PURPLE, align=WD_ALIGN_PARAGRAPH.CENTER)
            continue
        if t.upper() in ("INDICE", "ÍNDICE") and idx_para is None:
            rewrite(p, "Índice", size=18, bold=True, color=PURPLE)
            set_outline(p, None)
            idx_para = p
            continue
        if idx_para is not None and body_start is None:
            if is_purple(p):
                ct = clean_title(t)
                if ct in seen_toc_titles:
                    body_start = i
                    break
                seen_toc_titles.append(ct)
                manual.append(i)

    if body_start is None:
        raise SystemExit("No se detectó inicio del cuerpo")

    print("manual toc", len(manual), "body_start", body_start)

    for i in reversed(manual):
        delete_paragraph(doc.paragraphs[i])

    # re-find índice
    idx_para = None
    for p in doc.paragraphs:
        if p.text.strip() == "Índice":
            idx_para = p
            break
    insert_toc_after(idx_para)

    # --- títulos del cuerpo ---
    h1 = 0
    h2 = 0
    count_h1 = count_h2 = 0
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t or not is_purple(p):
            continue
        if t in ("PARQUE NACIONAL ROCCE",) or t.upper().startswith("AARÓN") or t == "Índice":
            continue
        title = clean_title(t)
        if is_h2_title(title):
            h2 += 1
            numbered = f"{h1}.{h2}. {title}" if h1 else title
            rewrite(p, numbered, size=13, bold=True, color=PURPLE)
            set_outline(p, 1)
            try:
                p.style = "Heading 2"
            except Exception:
                pass
            count_h2 += 1
        else:
            h1 += 1
            h2 = 0
            numbered = f"{h1}. {title}"
            rewrite(p, numbered, size=16, bold=True, color=PURPLE)
            set_outline(p, 0)
            try:
                p.style = "Heading 1"
            except Exception:
                pass
            count_h1 += 1

    # viñetas
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("●") or t.startswith("•"):
            text = re.sub(r"^[●•]\s*", "", t)
            try:
                p.style = "List Bullet"
            except Exception:
                pass
            rewrite(p, text, size=12, color=BLACK)
            set_outline(p, None)

    doc.save(str(OUT))
    print(f"Saved H1={count_h1} H2={count_h2}")

    ps = f"""
$ErrorActionPreference='Stop'
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
$d=$word.Documents.Open('{OUT}')
$d.Repaginate()
foreach($toc in $d.TablesOfContents){{ $toc.Update() }}
$null=$d.Fields.Update()
$d.Repaginate()
foreach($toc in $d.TablesOfContents){{ $toc.Update() }}
$d.Save()
try {{ $d.SaveAs([ref]'{ODT}', [ref]15); 'ODT_OK' }} catch {{ $_.Exception.Message }}
$d.Close(); $word.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($word)|Out-Null
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        print(r.stderr)

    doc2 = Document(str(OUT))
    toc = [p.text.strip() for p in doc2.paragraphs if p.style and str(p.style.name).startswith("toc")]
    print("TOC", len(toc))
    for t in toc:
        print(" ", t[:110])


if __name__ == "__main__":
    main()
