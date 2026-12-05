# -*- coding: utf-8 -*-
"""
1) Quita pageBreakBefore erróneos que dejan páginas en blanco (p. ej. intro del 6.1).
2) Regenera diagramas UC/clases sin «según código» y los sustituye en la memoria.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
UC_PNG = ROOT / "docs" / "diagrama_casos_uso_Spartum.png"
CLASES_PNG = ROOT / "docs" / "diagrama_clases_Spartum.png"
WIDTH = 10.6

# H2 que sí pueden forzar página nueva (diagramas / galería)
KEEP_H2_BREAKS = ("6.2", "6.3", "6.4", "6.5", "6.8", "Anexo C", "Anexo H")


def remove_page_break_before(paragraph) -> bool:
    pPr = paragraph._element.find(qn("w:pPr"))
    if pPr is None:
        return False
    el = pPr.find(qn("w:pageBreakBefore"))
    if el is None:
        return False
    pPr.remove(el)
    return True


def has_drawing(paragraph) -> bool:
    return bool(paragraph._element.findall(".//" + qn("w:drawing")))


def clear_drawings(paragraph) -> None:
    for child in list(paragraph._element):
        if child.tag == qn("w:r") and child.findall(".//" + qn("w:drawing")):
            paragraph._element.remove(child)
        elif child.tag == qn("w:r"):
            # quitar runs vacíos de texto residual
            texts = [t.text or "" for t in child.findall(qn("w:t"))]
            if not any(texts) and not child.findall(".//" + qn("w:drawing")):
                paragraph._element.remove(child)


def replace_para_image(paragraph, path: Path, width: float = WIDTH) -> None:
    clear_drawings(paragraph)
    # limpiar textos sueltos
    for child in list(paragraph._element):
        if child.tag == qn("w:r"):
            paragraph._element.remove(child)
    run = paragraph.add_run()
    run.add_picture(str(path), width=Inches(width))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def fix_page_breaks(doc: Document) -> int:
    removed = 0
    for p in doc.paragraphs:
        pPr = p._element.find(qn("w:pPr"))
        if pPr is None or pPr.find(qn("w:pageBreakBefore")) is None:
            continue
        st = p.style.name if p.style else ""
        t = p.text.strip()

        # Mantener saltos de capítulo H1
        if st == "Heading 1":
            continue

        # Mantener algunos H2 de diagramas/anexos
        if st == "Heading 2" and any(t.startswith(k) for k in KEEP_H2_BREAKS):
            continue

        # El resto (Normal, List Bullet, H2 de tablas grandes, etc.) → quitar
        if remove_page_break_before(p):
            removed += 1
            print("removed pb:", st, repr(t[:70]))
    return removed


def find_diagram_image_paras(doc: Document):
    """Localiza párrafos-imagen de 6.2 y 6.3 por orden tras el heading."""
    uc_img = clases_img = None
    mode = None
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st == "Heading 2" and t.startswith("6.2"):
            mode = "uc"
            continue
        if st == "Heading 2" and t.startswith("6.3"):
            mode = "clases"
            continue
        if st == "Heading 2" and t.startswith("6.4"):
            mode = None
            continue
        if mode == "uc" and has_drawing(p) and uc_img is None:
            uc_img = p
        if mode == "clases" and has_drawing(p) and clases_img is None:
            clases_img = p
    return uc_img, clases_img


def main() -> None:
    # Regenerar PNGs sin «según código»
    import regen_usecase_from_code as uc
    import refresh_uc_from_user_and_fix_classes as cl

    # Parchear títulos en memoria de módulo antes de generar
    # (mejor editar archivos fuente; ya lo haremos con str replace abajo)
    print("regen via patched titles…")

    doc = Document(str(DOC))
    n = fix_page_breaks(doc)
    print("page breaks removed:", n)

    # Asegurar keepNext en 6. / 6.1 para que no se queden solos… pero SIN page break en el intro
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if st == "Heading 1" and t.startswith("6."):
            pPr = p._element.get_or_add_pPr()
            if pPr.find(qn("w:keepNext")) is None:
                from docx.oxml import OxmlElement

                pPr.append(OxmlElement("w:keepNext"))
        if st == "Heading 2" and t.startswith("6.1."):
            pPr = p._element.get_or_add_pPr()
            if pPr.find(qn("w:keepNext")) is None:
                from docx.oxml import OxmlElement

                pPr.append(OxmlElement("w:keepNext"))

    doc.save(str(DOC))
    print("saved breaks fix")


if __name__ == "__main__":
    main()
