# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"


def set_run_font(run, size=12):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)


def find_heading(doc, text):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == text:
            return i
    return None


def clear_until_next_heading(doc, start_idx, next_level_max=2):
    start_el = doc.paragraphs[start_idx]._element
    to_remove = []
    el = start_el.getnext()
    while el is not None:
        if el.tag == qn("w:p"):
            p = Paragraph(el, doc.paragraphs[start_idx]._parent)
            style = p.style.name if p.style else ""
            if style.startswith("Heading"):
                try:
                    level = int(style.replace("Heading ", ""))
                except ValueError:
                    break
                if level <= next_level_max:
                    break
            to_remove.append(el)
        elif el.tag == qn("w:tbl"):
            to_remove.append(el)
        else:
            to_remove.append(el)
        el = el.getnext()
    for node in to_remove:
        parent = node.getparent()
        if parent is not None:
            parent.remove(node)


def insert_after(paragraph, text=""):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if text:
        run = np.add_run(text)
        set_run_font(run, 12)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))
    idx = find_heading(doc, "13.4. Valoración personal")
    if idx is None:
        raise SystemExit("No 13.4")
    clear_until_next_heading(doc, idx, next_level_max=2)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Con Spartum he juntado casi todo lo del ciclo en algo que se puede abrir en el navegador: "
        "PHP, base de datos, roles, Stripe y un hosting de verdad. Me ha costado más de lo que "
        "esperaba el correo en HelioHost y cuidar el CSS de Tailwind al desplegar, pero también "
        "es de lo que más he aprendido.",
    )
    insert_after(
        cursor,
        "Me quedo con la sensación de haber sacado un proyecto usable y documentado, no solo "
        "ejercicios sueltos. La próxima vez planificaría antes el SMTP y las tareas del día a día.",
    )

    doc.save(str(doc_path))
    print(f"OK 13.4 -> {doc_path.name}")


if __name__ == "__main__":
    try:
        fill(DOC)
        try:
            shutil.copy2(DOC, DOC_CU)
            print(f"Sync -> {DOC_CU.name}")
        except PermissionError:
            print(f"AVISO: no se pudo copiar a {DOC_CU.name}")
    except PermissionError:
        print(f"AVISO: {DOC.name} bloqueado; escribiendo en {DOC_CU.name}")
        fill(DOC_CU)
