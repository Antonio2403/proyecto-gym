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

HEADERS = ["Riesgo", "Impacto", "Mitigación / prevención"]
ROWS = [
    [
        "R1. Fallo SMTP / correos no entregados",
        "Alto",
        "Configurar MAIL_* en HelioHost; revisar spam; documentar incidencias (§12.1); "
        "ticket de recuperación alternativo por DNI.",
    ],
    [
        "R2. Caída o límites del hosting",
        "Medio",
        "Código en GitHub; redeploy según §9.2; monitorizar disco/tráfico en Plesk.",
    ],
    [
        "R3. Pérdida o corrupción de datos",
        "Alto",
        "Export dump periódico de MySQL; backups Plesk; plan de recuperación (§9.5 / §11.1).",
    ],
    [
        "R4. Incidencias Stripe (claves, modo test, rechazos)",
        "Medio",
        "Solo claves test en desarrollo; mensajes claros al usuario; no mezclar live sin revisión.",
    ],
    [
        "R5. Sesión / CSRF o acceso indebido",
        "Medio–alto",
        "Tokens CSRF, cookies Secure en HTTPS, hashes de contraseña, roles en servidor.",
    ],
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


def fill_104(doc: Document) -> None:
    idx = find_heading(doc, "10.4. Informes / listados (opcional)")
    if idx is None:
        raise SystemExit("No se encuentra 10.4")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]
    insert_after(
        cursor,
        "No aplica. Spartum no incluye exportación de informes o listados a CSV/PDF u otro "
        "formato descargable; los listados se consultan en pantalla (con filtros y paginación). "
        "Si en el futuro se añadiera exportación, se documentaría aquí.",
        size=12,
        italic=True,
        color=GRAY,
    )


def fill_11(doc: Document) -> None:
    idx = find_heading(doc, "11. Riesgos y prevención")
    if idx is None:
        raise SystemExit("No se encuentra 11")
    # Clear until 11.1 (Heading 2) — next_level_max=2 stops at 11.1
    clear_until_next_heading(doc, idx, next_level_max=2)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Se identifican los riesgos principales del despliegue y operación de Spartum "
        "(hosting, correo, datos, pagos y seguridad de sesión), con impacto y medidas "
        "preventivas. El detalle de problemas ya ocurridos está en el §12; el plan de "
        "backup se concreta en el §11.1 y el §9.5.",
    )
    cursor = insert_after(cursor, "Matriz de riesgos (≥ 3)", size=12, bold=True)
    add_table_after(cursor, HEADERS, ROWS)
    cursor = para_after_table(cursor)
    insert_after(
        cursor,
        "Medidas transversales: control de versiones, despliegue reproducible (§9.2), "
        "gestión de incidencias (§8.8) y no almacenar secretos en el repositorio.",
        size=11,
    )


def fill_111(doc: Document) -> None:
    idx = find_heading(doc, "11.1. Plan de copias de seguridad")
    if idx is None:
        raise SystemExit("No se encuentra 11.1")
    clear_until_next_heading(doc, idx, next_level_max=2)
    cursor = doc.paragraphs[idx]
    cursor = insert_after(
        cursor,
        "El plan operativo de copias está descrito en el §9.5. Resumen:",
    )
    for b in (
        "Código: repositorio GitHub (push frecuentes).",
        "Base de datos: Export dump / Backup Plesk de forma periódica o antes de cambios grandes.",
        ".env: copia fuera de Git; no versionar secretos.",
        "Recuperación: redeploy desde Git + Import SQL + restaurar .env (§9.2).",
    ):
        cursor = insert_after(cursor, b, bullet=True)


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))
    fill_104(doc)
    fill_11(doc)
    fill_111(doc)
    doc.save(str(doc_path))
    print(f"OK 10.4 N/A + §11 -> {doc_path.name}")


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
