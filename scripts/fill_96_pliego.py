# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
CAP = ROOT / "docs" / "capturas_ui"
FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)

HEADERS = ["Requisito del pliego", "Estado", "Evidencia"]
ROWS = [
    ["Aplicación pública accesible", "Cumple", "https://antoniojesusmora.helioho.st (§9.2)"],
    ["CRUD ≥ 4 entidades", "Cumple", "Clientes, monitores, planes, actividades, salas, materiales…"],
    ["≥ 3 roles diferenciados", "Cumple", "Admin, monitor, cliente, fisio"],
    ["Correos automáticos", "Cumple", "§7.6"],
    ["AJAX / listados dinámicos", "Cumple", "§7.5"],
    ["Filtros y paginación", "Cumple", "Admin / monitor / feedback"],
    ["Interfaz responsive", "Cumple", "§7.8 y §8.4"],
    ["Pagos (pasarela)", "Cumple", "Stripe modo prueba (§7.7)"],
    ["Pruebas documentadas (≥ 5)", "Cumple", "§8.2"],
    ["Encuesta de satisfacción (≥ 1)", "Cumple", "§8.6 / Anexo E"],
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


def insert_image_after(paragraph, path: Path, width_inches=5.2):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = 1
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
    shots = (
        "ui_24_a11y_botones_inicio.png",
        "ui_08_admin_panel.png",
        "ui_10_monitor_panel.png",
        "ui_03_panel_cliente.png",
    )
    for name in shots:
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "9.6. Cumplimiento del pliego (app pública, CRUD, roles)")
    if idx is None:
        raise SystemExit("No se encuentra 9.6")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Se comprueba el cumplimiento de los requisitos principales del pliego (RA): aplicación "
        "publicada, operaciones CRUD suficientes y roles diferenciados. El detalle de calidad "
        "está en el §8.7; el checklist formal RA1–RA4 se amplía en el Anexo H.",
    )

    cursor = insert_after(cursor, "Resumen frente al pliego", size=12, bold=True)
    add_table_after(cursor, HEADERS, ROWS)
    cursor = para_after_table(cursor)

    for b in (
        "App pública: HelioHost con HTTPS.",
        "CRUD y roles: paneles de administración, monitor y cliente (y fisio) operativos con datos demo.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    figs = [
        ("ui_24_a11y_botones_inicio.png", "Figura 9.6-1. Aplicación pública: inicio en HelioHost (HTTPS)."),
        ("ui_08_admin_panel.png", "Figura 9.6-2. Rol administrador: panel con acceso a CRUD y gestión."),
        ("ui_10_monitor_panel.png", "Figura 9.6-3. Rol monitor: panel de clases / gestión operativa."),
        ("ui_03_panel_cliente.png", "Figura 9.6-4. Rol cliente: panel del socio (reservas y plan)."),
    ]
    for fname, cap in figs:
        cursor = insert_image_after(cursor, CAP / fname, width_inches=5.1)
        cursor = insert_after(cursor, cap, size=10, italic=True, color=GRAY)

    doc.save(str(doc_path))
    print(f"OK 9.6 -> {doc_path.name}")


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
