# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)

HEADERS = ["Indicador", "Criterio", "Estado", "Evidencia"]
ROWS = [
    ["CRUD de entidades", "≥ 4 CRUD operativos", "Cumple", "Clientes, monitores, planes, actividades, salas, materiales…"],
    ["Roles", "≥ 3 roles diferenciados", "Cumple", "Admin, monitor, cliente, fisio (apartados 2 / 7)"],
    ["Correo", "≥ 3 emails automáticos", "Cumple", "Apartado 7.6 (registro, reservas, contacto…)"],
    ["AJAX", "≥ 2 procesos asíncronos", "Cumple", "Listados admin, horas fisio, etc. (apartado 7.5)"],
    ["Listados", "Filtros + paginación", "Cumple", "Admin / monitor / feedback"],
    ["Responsive", "PC, tablet y móvil", "Cumple", "Apartados 7.8 y 8.4 (Fig. 8.4-1/2/3)"],
    ["Validaciones", "FE + BE + CSRF", "Cumple", "Apartados 7.4 y 8.3"],
    ["Accesibilidad", "WCAG básica", "Cumple", "Apartado 8.5 (alt, labels, ARIA, foco)"],
    ["Pagos", "Pasarela operativa (prueba)", "Cumple", "Stripe Payment Element (apartados 7.7 / 7.10)"],
    ["Despliegue", "App pública accesible", "Cumple", "HelioHost (apartados 7.9 / 7.10)"],
    ["Pruebas", "≥ 5 casos documentados", "Cumple", "Apartado 8.2 (6 casos con capturas)"],
    ["Satisfacción", "≥ 1 encuesta", "Cumple", "Apartado 8.6 y Anexo E (n = 5)"],
    ["Diseño BD/UML", "E/R y diagramas", "Cumple", "Apartados 6.3 a 6.6"],
]


def set_run_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def find_heading(doc, text):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == text:
            return i
    return None


def clear_until_next_heading(doc, start_idx, next_level_max=3):
    to_remove = []
    for i in range(start_idx + 1, len(doc.paragraphs)):
        p = doc.paragraphs[i]
        style = p.style.name if p.style else ""
        if style.startswith("Heading"):
            try:
                level = int(style.replace("Heading ", ""))
            except ValueError:
                break
            if level <= next_level_max:
                break
        to_remove.append(p)
    for p in to_remove:
        el = p._element
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)


def insert_after(paragraph, text="", size=12, bold=False, italic=False, color=None, bullet=False):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if bullet:
        try:
            np.style = "List Bullet"
        except Exception:
            pass
    if text:
        run = np.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def add_table_after(paragraph, headers, rows, header_size=9, cell_size=8):
    doc = paragraph.part.document
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=header_size, bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=cell_size)
    tbl = table._tbl
    tbl.getparent().remove(tbl)
    paragraph._element.addnext(tbl)
    return table


def para_after_table(paragraph):
    tbl = paragraph._element.getnext()
    new_el = OxmlElement("w:p")
    if tbl is not None and tbl.tag == qn("w:tbl"):
        tbl.addnext(new_el)
    else:
        paragraph._element.addnext(new_el)
    return Paragraph(new_el, paragraph._parent)


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))
    idx = find_heading(doc, "8.7. Indicadores de calidad y checklist")
    if idx is None:
        raise SystemExit("No se encuentra 8.7")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "La calidad del proyecto se controla con indicadores alineados al pliego (RA) y a lo "
        "comprobado en las secciones 7 y 8: funcionalidad (CRUD, roles, AJAX, pagos), "
        "usabilidad (responsive, accesibilidad, encuesta) y verificación (pruebas documentadas, "
        "despliegue público). El checklist RA completo se recoge en el Anexo H; aquí se resume "
        "el estado operativo.",
    )
    for b in (
        "Indicadores funcionales: CRUD ≥ 4, ≥ 3 roles, correos, AJAX, filtros/paginación, Stripe.",
        "Indicadores de UX/calidad: responsive, validaciones FE/BE, WCAG básica, encuesta piloto.",
        "Indicadores de verificación: ≥ 5 pruebas con capturas y aplicación publicada en HelioHost.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(cursor, "Checklist de calidad (resumen)", size=12, bold=True)
    add_table_after(cursor, HEADERS, ROWS)
    cursor = para_after_table(cursor)

    cursor = insert_after(
        cursor,
        "Conclusión: los indicadores revisados cumplen el criterio mínimo exigido. "
        "Pendientes de ampliar en memoria (no bloquean este checklist): detalle de incidencias "
        "(apartado 8.8) y el Anexo H formal RA1–RA4.",
        size=11,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 8.7 -> {doc_path.name}")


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
