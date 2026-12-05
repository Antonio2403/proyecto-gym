# -*- coding: utf-8 -*-
"""Reestructura proyecto_rocce_remake.docx manteniendo el morado #650953."""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm
from docx.text.paragraph import Paragraph

SRC = Path(r"C:\Users\anton\Downloads\proyecto_rocce_remake.docx")
OUT_DOCX = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.docx")
OUT_ODT = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.odt")

PURPLE = RGBColor(0x65, 0x09, 0x53)
FONT = "Times New Roman"

# Títulos del índice manual (sin numerar) → título limpio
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

H2_KEYS = {
    "caso de uso",
    "caso de clase",
    "caso de secuencia",
    "configuración de la base de datos",
    "configuración del servidor de hosting",
    "configuración del servicio smtp",
}


def is_purple_para(p: Paragraph) -> bool:
    for r in p.runs:
        try:
            if r.font.color and r.font.color.rgb and str(r.font.color.rgb).upper() == "650953":
                return True
        except Exception:
            pass
    return False


def set_run_font(run, *, size=12, bold=False, color=None, italic=False):
    run.font.name = FONT
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def rewrite_para(p: Paragraph, text: str, *, size=12, bold=False, color=None, italic=False, align=None):
    for r in p.runs:
        r.text = ""
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=size, bold=bold, color=color, italic=italic)
    else:
        run = p.add_run(text)
        set_run_font(run, size=size, bold=bold, color=color, italic=italic)
    if align is not None:
        p.alignment = align


def delete_paragraph(p: Paragraph):
    el = p._element
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def insert_after(paragraph: Paragraph, text="", *, size=12, bold=False, color=None, style=None):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if style:
        try:
            np.style = style
        except Exception:
            pass
    if text:
        run = np.add_run(text)
        set_run_font(run, size=size, bold=bold, color=color)
    return np


def insert_toc_after(paragraph: Paragraph):
    np = insert_after(paragraph, "")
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
    t.text = "Actualice el índice en Word (clic derecho → Actualizar campos)."
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    r.append(fc1)
    r.append(instr)
    r.append(fc2)
    r.append(t)
    r.append(fc3)
    return np


def clean_title(t: str) -> str:
    t = t.strip()
    return TITLE_FIXES.get(t, t)


def level_for(title: str) -> int:
    low = title.lower()
    for k in H2_KEYS:
        if low.startswith(k):
            return 2
    if low in {"configuración"}:
        return 1
    return 1


def main():
    shutil.copy2(SRC, OUT_DOCX)
    doc = Document(str(OUT_DOCX))

    # Márgenes algo más académicos
    for sec in doc.sections:
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(3.0)
        sec.right_margin = Cm(2.5)

    # 1) Localizar bloque índice manual y títulos de portada
    idx_para = None
    manual_toc_idxs = []
    body_started = False
    first_body_title_i = None

    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if not t:
            continue
        if t.upper() in ("INDICE", "ÍNDICE") and idx_para is None:
            idx_para = p
            continue
        if idx_para is not None and first_body_title_i is None:
            # entradas del índice: purple titles hasta repetir el primero del cuerpo
            if is_purple_para(p) and t not in ("PARQUE NACIONAL ROCCE", "AARÓN GONZÁLEZ SANTANA", "INDICE", "Índice"):
                # si ya vimos este título antes en el TOC, empieza el cuerpo
                prev = [doc.paragraphs[j].text.strip() for j in manual_toc_idxs]
                if t in prev or clean_title(t) in [clean_title(x) for x in prev]:
                    first_body_title_i = i
                    body_started = True
                    break
                manual_toc_idxs.append(i)

    if first_body_title_i is None:
        # fallback: segunda aparición de "¿De que"
        seen = False
        for i, p in enumerate(doc.paragraphs):
            t = p.text.strip()
            if "De que va la pagina" in t or "De qué va la página" in t:
                if seen:
                    first_body_title_i = i
                    break
                seen = True

    print("manual toc paras", len(manual_toc_idxs), "body start", first_body_title_i)

    # 2) Portada
    for p in doc.paragraphs[:5]:
        t = p.text.strip()
        if t == "PARQUE NACIONAL ROCCE":
            rewrite_para(p, t, size=28, bold=True, color=PURPLE, align=WD_ALIGN_PARAGRAPH.CENTER)
            try:
                p.style = "Title"
            except Exception:
                pass
        elif t.upper().startswith("AARÓN") or t.upper().startswith("AARON"):
            rewrite_para(p, t, size=16, bold=True, color=PURPLE, align=WD_ALIGN_PARAGRAPH.CENTER)
        elif t.upper() in ("INDICE", "ÍNDICE"):
            rewrite_para(p, "Índice", size=18, bold=True, color=PURPLE)
            try:
                p.style = "Heading 1"
            except Exception:
                pass
            # heading 1 en índice no conviene para TOC del cuerpo; dejar Normal estilizado
            try:
                p.style = "Normal"
            except Exception:
                pass

    # 3) Borrar índice manual
    for i in reversed(manual_toc_idxs):
        delete_paragraph(doc.paragraphs[i])

    # Re-localizar Índice
    idx_para = None
    for p in doc.paragraphs:
        if p.text.strip() == "Índice":
            idx_para = p
            break
    if idx_para is None:
        raise SystemExit("No Índice")

    # Insertar TOC
    insert_toc_after(idx_para)

    # 4) Convertir títulos purple del cuerpo en Heading 1/2 numerados
    # Recoger títulos body en orden
    body_titles = []
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if not t or not is_purple_para(p):
            continue
        if t in ("PARQUE NACIONAL ROCCE", "AARÓN GONZÁLEZ SANTANA", "Índice"):
            continue
        # saltar placeholder del TOC field
        if "Actualice el índice" in t:
            continue
        body_titles.append((i, p, clean_title(t)))

    # Numeración H1 secuencial; H2 bajo el H1 actual
    h1 = 0
    h2 = 0
    for i, p, title in body_titles:
        lvl = level_for(title)
        if lvl == 1:
            h1 += 1
            h2 = 0
            numbered = f"{h1}. {title}"
            try:
                p.style = "Heading 1"
            except Exception:
                pass
            rewrite_para(p, numbered, size=16, bold=True, color=PURPLE)
        else:
            h2 += 1
            numbered = f"{h1}.{h2}. {title}" if h1 else title
            try:
                p.style = "Heading 2"
            except Exception:
                pass
            rewrite_para(p, numbered, size=13, bold=True, color=PURPLE)

    # 5) Viñetas ● → List Bullet + cuerpo TNR
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        if st.startswith("Heading") or st.startswith("toc"):
            continue
        t = p.text.strip()
        if not t or t == "Índice" or "Actualice el índice" in t:
            continue
        if t.startswith("●") or t.startswith("•"):
            text = re.sub(r"^[●•]\s*", "", t)
            try:
                p.style = "List Bullet"
            except Exception:
                pass
            rewrite_para(p, text, size=12, color=RGBColor(0, 0, 0))

    doc.save(str(OUT_DOCX))
    print("Saved", OUT_DOCX)

    # Actualizar TOC con Word + export ODT
    ps = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open('{OUT_DOCX}')
$doc.Repaginate()
foreach ($toc in $doc.TablesOfContents) {{ $toc.Update() }}
$null = $doc.Fields.Update()
$doc.Repaginate()
foreach ($toc in $doc.TablesOfContents) {{ $toc.Update() }}
$doc.Save()
# ODT = 115? wdFormatOpenDocumentText = 15 in some versions; use FileFormat 15
try {{
  $doc.SaveAs([ref]'{OUT_ODT}', [ref]15)
  Write-Output 'ODT_OK'
}} catch {{
  Write-Output ('ODT_FAIL: ' + $_.Exception.Message)
}}
$doc.Close()
$word.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr)

    # verify
    doc2 = Document(str(OUT_DOCX))
    heads = [(p.style.name, p.text.strip()[:80]) for p in doc2.paragraphs if p.style and p.style.name.startswith("Heading") and p.text.strip()]
    print("headings", len(heads))
    for h in heads[:15]:
        print(" ", h)
    print(" ...")
    for h in heads[-8:]:
        print(" ", h)


if __name__ == "__main__":
    main()
