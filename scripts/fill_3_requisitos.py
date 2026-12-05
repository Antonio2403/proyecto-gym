# -*- coding: utf-8 -*-
"""§3 Catálogo de requisitos."""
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

RF = [
    ["RF01", "Registro y confirmación por email", "Cliente", "Necesidad de alta digital"],
    ["RF02", "Login / logout / sesión", "Todos", "Acceso controlado"],
    ["RF03", "CRUD clientes + listados AJAX", "Admin", "Gestión de socios"],
    ["RF04", "CRUD monitores", "Admin", "Personal docente"],
    ["RF05", "CRUD planes / suscripciones", "Admin", "Oferta comercial"],
    ["RF06", "CRUD actividades y horarios", "Admin", "Programación de clases"],
    ["RF07", "Inscripción / cancelación a clases", "Cliente", "Reservas sin papel"],
    ["RF08", "Solicitudes monitor ↔ admin", "Monitor/Admin", "Comunicación interna"],
    ["RF09", "CRUD salas y materiales", "Monitor", "Inventario del centro"],
    ["RF10", "Pago de plan (Stripe)", "Cliente", "Cobro online"],
    ["RF11", "Contacto / feedback + respuesta", "Público/Admin", "Atención al usuario"],
    ["RF12", "Recuperación de cuenta", "Cliente/Admin", "No perder acceso"],
    ["RF13", "Citas fisioterapia", "Cliente/Fisio", "Servicio asociado al plan"],
    ["RF14", "Acceso centro / faltas", "Cliente/Monitor", "Control de asistencia"],
    ["RF15", "Baja / reactivación de cuenta", "Cliente", "Ciclo de vida del socio"],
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


def add_table_after(paragraph, headers, rows, hs=9, cs=8):
    doc = paragraph.part.document
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=hs, bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=cs)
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


def fill_block(doc, heading, builder, next_level=3):
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit(f"Falta {heading}")
    clear_until_next_heading(doc, idx, next_level_max=next_level)
    cursor = doc.paragraphs[idx]
    return builder(cursor)


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))

    def b31(c):
        c = insert_after(c, "Requisitos expresados desde el punto de vista del usuario del centro:")
        for t in (
            "RU01. Como socio quiero reservar clases online y ver mi plan.",
            "RU02. Como monitor quiero pasar lista y gestionar la sala asignada.",
            "RU03. Como admin quiero dar de alta planes, socios y responder incidencias.",
            "RU04. Como fisio quiero ver y confirmar citas de mis pacientes socios.",
        ):
            c = insert_after(c, t, bullet=True)
        return c

    def b32(c):
        c = insert_after(
            c,
            "Requisitos funcionales implementados (≥ 10), con trazabilidad a la necesidad de digitalizar el gimnasio:",
        )
        add_table_after(c, ["ID", "Requisito", "Actor", "Trazabilidad"], RF, hs=8, cs=7)
        return para_after_table(c)

    def b33(c):
        c = insert_after(c, "Requisitos no funcionales principales:")
        for t in (
            "Seguridad: CSRF, sesiones HttpOnly/Secure en HTTPS, contraseñas hasheadas, roles en servidor.",
            "Usabilidad: interfaz responsive, mensajes flash, ayuda en formularios.",
            "Disponibilidad: despliegue público HelioHost; backups documentados (§9.5).",
            "Legales / privacidad: cookies, datos personales en BD (ampliar en Anexo G / §4.5).",
            "Rendimiento: listados AJAX con paginación y filtros para no cargar tablas enteras.",
        ):
            c = insert_after(c, t, bullet=True)
        return c

    def b34(c):
        c = insert_after(c, "Stack tecnológico exigido / usado:")
        for t in (
            "PHP ≥ 8.1, Apache, MySQL/MariaDB, Composer (Bramus Router, Stripe PHP, PHPMailer, phpdotenv).",
            "Front: Tailwind CSS 4 (CSS compilado), JavaScript propio (validación, AJAX, UI).",
            "Servicios: SMTP HelioHost, Stripe modo test, repositorio GitHub.",
        ):
            c = insert_after(c, t, bullet=True)
        return c

    def b35(c):
        c = insert_after(c, "Interfaz y experiencia de usuario:")
        for t in (
            "Diseño responsive (PC / tablet / móvil) con menú hamburguesa.",
            "Notificaciones en pantalla (éxito / error) y correos de aviso.",
            "Filtros y paginación en listados admin/monitor.",
            "Payment Element de Stripe embebido en /pago.",
        ):
            c = insert_after(c, t, bullet=True)
        return c

    def b36(c):
        c = insert_after(c, "Reglas de negocio relevantes:")
        for t in (
            "Confirmación de email antes de operar plenamente como socio.",
            "Límite semanal de reservas según el plan contratado.",
            "Cancelación automática / aviso si una sesión no alcanza el mínimo de inscritos.",
            "No contratar un nuevo plan sin gestionar el activo (cancelación admin si aplica).",
            "Fisioterapia solo si el plan incluye fisio.",
            "Bloqueo temporal/permanente de cuentas desde admin.",
        ):
            c = insert_after(c, t, bullet=True)
        return c

    fill_block(doc, "3.1. Requisitos de usuario (≥3)", b31)
    fill_block(doc, "3.2. Requisitos funcionales (≥10)", b32)
    fill_block(doc, "3.3. Requisitos no funcionales", b33)
    fill_block(doc, "3.4. Requisitos tecnológicos", b34)
    fill_block(doc, "3.5. Requisitos de interfaz / UX", b35)
    fill_block(doc, "3.6. Reglas de negocio", b36, next_level=2)

    doc.save(str(doc_path))
    print(f"OK §3 -> {doc_path.name}")


if __name__ == "__main__":
    target = DOC
    try:
        # prefer main; if locked use cu that already has 1-2
        try:
            fill(DOC)
            target = DOC
        except PermissionError:
            fill(DOC_CU)
            target = DOC_CU
        if target == DOC:
            try:
                shutil.copy2(DOC, DOC_CU)
                print(f"Sync -> {DOC_CU.name}")
            except PermissionError:
                print("AVISO: no sync cu")
        else:
            print("Trabajando sobre _cu (cierra Word para sync a _relleno)")
            # also re-run resumen+1+2 expanded on cu
    except Exception as e:
        raise
