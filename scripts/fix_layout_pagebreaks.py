# -*- coding: utf-8 -*-
"""
Mejora de maquetación de la memoria:
- salto de página antes de cada Heading 1 (capítulos)
- tablas: no partir filas (cantSplit) + fila de cabecera repetida
- keep with next: títulos y párrafos justo antes de tablas / figuras
- comprimir rachas de párrafos vacíos
- page break antes de tablas muy grandes (diccionario, requisitos, etc.)
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.table import Table
from docx.text.paragraph import Paragraph

DOC = Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno.docx")
# Umbral: tablas con más filas empujan a página nueva (junto con su título previo)
LARGE_TABLE_ROWS = 12


def ensure_child(parent, tag: str):
    el = parent.find(qn(tag))
    if el is None:
        el = OxmlElement(tag)
        parent.append(el)
    return el


def set_bool_prop(parent, tag: str, on: bool = True) -> None:
    """Asegura w:tag (sin val=false) o lo elimina."""
    existing = parent.find(qn(tag))
    if on:
        if existing is None:
            parent.append(OxmlElement(tag))
    elif existing is not None:
        parent.remove(existing)


def pPr(paragraph) -> OxmlElement:
    pPr_el = paragraph._element.get_or_add_pPr()
    return pPr_el


def set_page_break_before(paragraph, on: bool = True) -> None:
    set_bool_prop(pPr(paragraph), "w:pageBreakBefore", on)


def set_keep_with_next(paragraph, on: bool = True) -> None:
    set_bool_prop(pPr(paragraph), "w:keepNext", on)


def set_keep_together(paragraph, on: bool = True) -> None:
    set_bool_prop(pPr(paragraph), "w:keepLines", on)


def set_widow_control(paragraph, on: bool = True) -> None:
    set_bool_prop(pPr(paragraph), "w:widowControl", on)


def para_has_drawing(paragraph) -> bool:
    return bool(paragraph._element.findall(".//" + qn("w:drawing")))


def para_has_page_break_run(paragraph) -> bool:
    for br in paragraph._element.findall(".//" + qn("w:br")):
        if br.get(qn("w:type")) == "page":
            return True
    return False


def set_row_cant_split(row) -> None:
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    set_bool_prop(trPr, "w:cantSplit", True)


def set_row_header(row, on: bool = True) -> None:
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    set_bool_prop(trPr, "w:tblHeader", on)


def iter_body_blocks(doc: Document):
    """Yield ('p', Paragraph) | ('tbl', Table) in document order."""
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield "p", Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield "tbl", Table(child, doc)


def collapse_empty_paragraphs(doc: Document, max_empty: int = 1) -> int:
    """Elimina párrafos vacíos consecutivos extra (sin tocar saltos de sección)."""
    removed = 0
    streak = 0
    to_remove = []
    for kind, obj in iter_body_blocks(doc):
        if kind != "p":
            streak = 0
            continue
        p: Paragraph = obj
        # No tocar párrafos con sectPr (cambio de orientación)
        pPr_el = p._element.find(qn("w:pPr"))
        if pPr_el is not None and pPr_el.find(qn("w:sectPr")) is not None:
            streak = 0
            continue
        if para_has_drawing(p) or para_has_page_break_run(p):
            streak = 0
            continue
        if p.text.strip():
            streak = 0
            continue
        streak += 1
        if streak > max_empty:
            to_remove.append(p)

    for p in to_remove:
        el = p._element
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)
            removed += 1
    return removed


def style_name(p: Paragraph) -> str:
    try:
        return p.style.name if p.style else ""
    except Exception:
        return ""


def main() -> None:
    doc = Document(str(DOC))
    stats = {
        "h1_breaks": 0,
        "large_tbl_breaks": 0,
        "keep_next": 0,
        "tbl_rows": 0,
        "tbl_headers": 0,
        "empty_removed": 0,
    }

    # 1) Tablas: cantSplit + cabecera
    for table in doc.tables:
        for i, row in enumerate(table.rows):
            set_row_cant_split(row)
            stats["tbl_rows"] += 1
            if i == 0:
                set_row_header(row, True)
                stats["tbl_headers"] += 1

    # 2) Recorrido del body: page breaks, keep with next
    blocks = list(iter_body_blocks(doc))
    for i, (kind, obj) in enumerate(blocks):
        if kind != "p":
            continue
        p: Paragraph = obj
        st = style_name(p)
        text = p.text.strip()

        # Widow/orphan + keep lines en títulos
        if st.startswith("Heading"):
            set_widow_control(p, True)
            set_keep_together(p, True)
            set_keep_with_next(p, True)
            stats["keep_next"] += 1

        # Salto de página antes de cada capítulo (Heading 1)
        if st == "Heading 1" and text:
            # Evitar si el párrafo ya fuerza salto
            pPr_el = p._element.find(qn("w:pPr"))
            already = (
                pPr_el is not None and pPr_el.find(qn("w:pageBreakBefore")) is not None
            )
            if not already:
                set_page_break_before(p, True)
                stats["h1_breaks"] += 1

        # Imagen → mantener con el siguiente (p. ej. pie «Figura …»)
        if para_has_drawing(p):
            set_keep_with_next(p, True)
            set_keep_together(p, True)
            stats["keep_next"] += 1

        # Pie de figura: no quedar solo al final de página (keep with previous via keepLines)
        if text.startswith("Figura ") or text.startswith("Figura."):
            set_keep_together(p, True)
            set_widow_control(p, True)

        # Párrafo inmediatamente anterior a una tabla
        if i + 1 < len(blocks) and blocks[i + 1][0] == "tbl":
            set_keep_with_next(p, True)
            set_keep_together(p, True)
            stats["keep_next"] += 1

            tbl: Table = blocks[i + 1][1]
            nrows = len(tbl.rows)
            # Tablas grandes: página nueva en el título/intro previo (si no es H1 ya roto)
            if nrows >= LARGE_TABLE_ROWS and st != "Heading 1":
                # Si el título está 1–2 párrafos antes, también
                target = p
                # Preferir Heading 2/3 cercano hacia atrás
                for j in range(i, max(-1, i - 3), -1):
                    if blocks[j][0] != "p":
                        break
                    pj: Paragraph = blocks[j][1]
                    sj = style_name(pj)
                    tj = pj.text.strip()
                    if sj.startswith("Heading") or tj:
                        target = pj
                        if sj.startswith("Heading"):
                            break
                pPr_el = target._element.find(qn("w:pPr"))
                already = (
                    pPr_el is not None
                    and pPr_el.find(qn("w:pageBreakBefore")) is not None
                )
                if not already and style_name(target) != "Heading 1":
                    set_page_break_before(target, True)
                    stats["large_tbl_breaks"] += 1

    # 3) Compactar vacíos
    stats["empty_removed"] = collapse_empty_paragraphs(doc, max_empty=1)

    # 4) Espaciado más contenido en Normal (sin tocar Heading)
    for p in doc.paragraphs:
        st = style_name(p)
        if st == "Normal" and p.text.strip():
            pf = p.paragraph_format
            if pf.space_after is None or pf.space_after > Pt(10):
                pf.space_after = Pt(6)
            if pf.space_before is None or pf.space_before > Pt(10):
                pf.space_before = Pt(0)

    doc.save(str(DOC))
    print("saved", DOC.name)
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
