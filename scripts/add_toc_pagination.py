# -*- coding: utf-8 -*-
"""
Portada + Índice sin número de página.
Cuerpo con numeración continua desde 1.
Índice con hipervínculos (TOC field \\h) y PAGEREF; se actualiza al abrir Word.
Restaura R1–R4 en §11 si estaban mezclados en el índice.
"""
from __future__ import annotations

import copy
import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Twips
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOCS = ROOT / "docs"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
DOC_CU = DOCS / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"


def set_run_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def find_para(doc, text):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == text:
            return i, p
    return None, None


def insert_after(paragraph, text="", size=12, bold=False, italic=False, style=None):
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
        set_run_font(run, size=size, bold=bold, italic=italic)
    np.paragraph_format.space_after = Pt(4)
    return np


def delete_paragraph(p):
    el = p._element
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def add_page_field(paragraph):
    """Inserta campo PAGE centrado."""
    run = paragraph.add_run()
    set_run_font(run, size=10)
    r = run._r
    fc1 = OxmlElement("w:fldChar")
    fc1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fc2 = OxmlElement("w:fldChar")
    fc2.set(qn("w:fldCharType"), "end")
    r.append(fc1)
    r.append(instr)
    r.append(fc2)


def ensure_update_fields(doc):
    settings = doc.settings.element
    # <w:updateFields w:val="true"/>
    existing = settings.find(qn("w:updateFields"))
    if existing is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)
    else:
        existing.set(qn("w:val"), "true")


def set_section_page_start(section, start: int | None):
    sectPr = section._sectPr
    pgNum = sectPr.find(qn("w:pgNumType"))
    if start is None:
        if pgNum is not None:
            if qn("w:start") in pgNum.attrib:
                del pgNum.attrib[qn("w:start")]
        return
    if pgNum is None:
        pgNum = OxmlElement("w:pgNumType")
        sectPr.append(pgNum)
    pgNum.set(qn("w:start"), str(start))


def clear_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    # vaciar
    for p in list(footer.paragraphs):
        p.clear()
    if not footer.paragraphs:
        footer.add_paragraph()
    # dejar un párrafo vacío
    while len(footer.paragraphs) > 1:
        delete_paragraph(footer.paragraphs[-1])
    p = footer.paragraphs[0]
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    p.text = ""
    return p


def configure_footer(section, *, show_number: bool):
    p = clear_footer(section)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if show_number:
        add_page_field(p)
    # También header no enlazado para evitar heredar rarezas
    section.header.is_linked_to_previous = False


def add_sect_break_before(paragraph, *, portrait=True):
    """
    Inserta un párrafo vacío ANTES de `paragraph` con sectPr.
    Ese sectPr cierra la sección anterior (portada o índice).
    """
    new_el = OxmlElement("w:p")
    paragraph._element.addprevious(new_el)
    np = Paragraph(new_el, paragraph._parent)

    body = paragraph.part.element.body
    base = copy.deepcopy(body.xpath("./w:sectPr")[0])
    for child in list(base):
        if child.tag == qn("w:type"):
            base.remove(child)
    typ = OxmlElement("w:type")
    typ.set(qn("w:val"), "nextPage")
    base.insert(0, typ)

    pgSz = base.find(qn("w:pgSz"))
    if pgSz is None:
        pgSz = OxmlElement("w:pgSz")
        base.append(pgSz)
    if portrait:
        if qn("w:orient") in pgSz.attrib:
            del pgSz.attrib[qn("w:orient")]
        pgSz.set(qn("w:w"), "11906")
        pgSz.set(qn("w:h"), "16838")

    pPr = new_el.get_or_add_pPr()
    for old in pPr.xpath("./w:sectPr"):
        pPr.remove(old)
    pPr.append(base)
    return np


def insert_toc_field(paragraph):
    """Inserta tras el párrafo un TOC con hipervínculos (\\h) niveles 1-2."""
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)

    run = np.add_run()
    r = run._r

    fc_begin = OxmlElement("w:fldChar")
    fc_begin.set(qn("w:fldCharType"), "begin")

    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '

    fc_sep = OxmlElement("w:fldChar")
    fc_sep.set(qn("w:fldCharType"), "separate")

    placeholder = OxmlElement("w:t")
    placeholder.set(qn("xml:space"), "preserve")
    placeholder.text = (
        "Actualice este índice en Word (clic derecho → Actualizar campos → Actualizar todo) "
        "para ver títulos, números de página e hipervínculos."
    )

    fc_end = OxmlElement("w:fldChar")
    fc_end.set(qn("w:fldCharType"), "end")

    r.append(fc_begin)
    r.append(instr)
    r.append(fc_sep)
    r.append(placeholder)
    r.append(fc_end)
    return np


def add_bookmark(paragraph, name: str):
    """Bookmark en el inicio del párrafo (para hipervínculos manuales de respaldo)."""
    # limpiar nombre
    safe = re.sub(r"[^A-Za-z0-9_]", "_", name)[:40]
    if not safe[0].isalpha():
        safe = "b_" + safe
    bid = abs(hash(safe)) % 1000000

    bookmark_start = OxmlElement("w:bookmarkStart")
    bookmark_start.set(qn("w:id"), str(bid))
    bookmark_start.set(qn("w:name"), safe)

    bookmark_end = OxmlElement("w:bookmarkEnd")
    bookmark_end.set(qn("w:id"), str(bid))

    paragraph._element.insert(0, bookmark_start)
    paragraph._element.append(bookmark_end)
    return safe


def restore_risks_to_11(doc, risk_texts):
    """Inserta R1–R4 bajo el párrafo intro de §11 si no están ya."""
    idx, h = find_para(doc, "11. Riesgos y prevención")
    if h is None:
        return
    # ¿ya existen?
    blob = "\n".join(p.text for p in doc.paragraphs[idx : idx + 15])
    if "R1 —" in blob:
        return
    # insertar tras el primer párrafo de contenido bajo el heading
    anchor = h
    for j in range(idx + 1, min(idx + 6, len(doc.paragraphs))):
        p = doc.paragraphs[j]
        if p.style and p.style.name.startswith("Heading"):
            break
        if p.text.strip():
            anchor = p
    # insertar en orden inverso
    for t in reversed(risk_texts):
        np = insert_after(anchor, t, size=11)
        try:
            np.style = "List Bullet"
        except Exception:
            pass


def rebuild_index_and_pagination(doc: Document):
    ensure_update_fields(doc)

    idx_i, idx_p = find_para(doc, "Índice")
    res_i, res_p = find_para(doc, "Resumen")
    if idx_p is None or res_p is None:
        raise SystemExit("No se encuentra Índice o Resumen")

    # Recoger riesgos mal ubicados entre Índice y Resumen
    risk_texts = []
    to_delete = []
    for i in range(idx_i + 1, res_i):
        p = doc.paragraphs[i]
        t = p.text.strip()
        if t.startswith("R1 —") or t.startswith("R2 —") or t.startswith("R3 —") or t.startswith("R4 —"):
            risk_texts.append(t)
        # no borrar aún el heading Índice
        to_delete.append(p)

    # Borrar contenido entre Índice y Resumen (excepto el propio heading Índice)
    for p in to_delete:
        delete_paragraph(p)

    # Re-localizar tras borrados
    _, idx_p = find_para(doc, "Índice")
    _, res_p = find_para(doc, "Resumen")

    # Índice no debe ser Heading 1 (no aparecer en el TOC)
    try:
        idx_p.style = "Normal"
    except Exception:
        pass
    # reformatear título
    for r in idx_p.runs:
        r.text = ""
    if idx_p.runs:
        idx_p.runs[0].text = "Índice"
        set_run_font(idx_p.runs[0], size=18, bold=True)
    else:
        run = idx_p.add_run("Índice")
        set_run_font(run, size=18, bold=True)

    # Insertar TOC justo después del título Índice
    insert_toc_field(idx_p)

    # Bookmarks en Heading 1 y 2 del cuerpo (ayuda a navegación)
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        if st in ("Heading 1", "Heading 2") and p.text.strip():
            add_bookmark(p, "toc_" + p.text.strip()[:30])

    # Restaurar riesgos en §11
    if risk_texts:
        restore_risks_to_11(doc, risk_texts)

    # --- Saltos de sección: Portada | Índice | Cuerpo ---
    _, idx_p = find_para(doc, "Índice")
    _, res_p = find_para(doc, "Resumen")

    # Evitar duplicar si ya hay sectPr justo antes
    def has_sect_before(p):
        prev = p._element.getprevious()
        if prev is None:
            return False
        return bool(prev.xpath("./w:pPr/w:sectPr"))

    if not has_sect_before(idx_p):
        add_sect_break_before(idx_p, portrait=True)

    _, res_p = find_para(doc, "Resumen")
    if not has_sect_before(res_p):
        add_sect_break_before(res_p, portrait=True)

    # Configurar footers de todas las secciones
    # Tras los 2 saltos nuevos: sec0=portada, sec1=índice, sec2+=cuerpo (+ paisajes previos)
    sections = list(doc.sections)
    print("sections after breaks:", len(sections))

    for i, sec in enumerate(sections):
        if i == 0:
            # Portada
            configure_footer(sec, show_number=False)
            set_section_page_start(sec, None)
        elif i == 1:
            # Índice
            configure_footer(sec, show_number=False)
            set_section_page_start(sec, None)
        else:
            configure_footer(sec, show_number=True)
            if i == 2:
                set_section_page_start(sec, 1)
            else:
                # continuar numeración (sin start)
                set_section_page_start(sec, None)

    # Márgenes pie un poco más generosos para el número
    for i, sec in enumerate(sections):
        if i >= 2:
            try:
                sec.footer_distance = Pt(14)
            except Exception:
                pass


def main():
    doc = Document(str(DOC))
    rebuild_index_and_pagination(doc)
    try:
        doc.save(str(DOC))
        print("Saved", DOC)
        shutil.copy2(DOC, DOC_CU)
        print("Synced", DOC_CU)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED relleno ->", DOC_CU)


if __name__ == "__main__":
    main()
