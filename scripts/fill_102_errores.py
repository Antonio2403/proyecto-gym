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

HEADERS = ["Situación / error", "Qué hacer"]
ROWS = [
    [
        "Login: contraseña o usuario incorrectos",
        "Revisar email/DNI y clave. Si no se recuerda la contraseña: enlace de recuperación en /login "
        "(«Crear ticket…» / /recuperar-contrasena) o restablecer con el correo. El admin puede gestionar "
        "tickets en /admin/recuperacion-cuenta.",
    ],
    [
        "Cuenta no confirmada / no puedo entrar tras registrarme",
        "Abrir el enlace del correo de confirmación. Revisar spam. Si no llega, comprobar SMTP (§12.1) "
        "o pedir reenvío / soporte.",
    ],
    [
        "Sesión caducada o error CSRF al enviar un formulario",
        "Recargar la página e iniciar sesión de nuevo; volver a enviar el formulario (token CSRF renovado).",
    ],
    [
        "Pago Stripe rechazado (p. ej. fondos insuficientes en test)",
        "Usar otra tarjeta de prueba de Stripe o reintentar. El mensaje se muestra en pantalla (§8.3).",
    ],
    [
        "No llega un correo (reserva, contacto, recuperación)",
        "Revisar spam; verificar configuración MAIL_* en el servidor. Documentado en incidentes SMTP.",
    ],
    [
        "No puedo reservar / clase completa",
        "Elegir otra hora o actividad con plazas; comprobar que el plan del socio está activo.",
    ],
    [
        "Página 404 tras un POST fallido",
        "Volver al menú o al login; no reenviar el mismo POST desde el historial del navegador.",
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


def insert_image_after(paragraph, path: Path, width_inches=5.1):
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
    for name in ("ui_20_notif_credenciales.png", "ui_02_login.png", "ui_19_stripe_error_fondos.png"):
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "10.2. Errores habituales y soluciones")
    if idx is None:
        raise SystemExit("No se encuentra 10.2")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Guía rápida para el usuario ante fallos frecuentes. En el caso de login incorrecto, "
        "Spartum ofrece recuperación de contraseña (correo y/o ticket con DNI) además del mensaje "
        "de error en pantalla.",
    )

    add_table_after(cursor, HEADERS, ROWS)
    cursor = para_after_table(cursor)

    cursor = insert_image_after(cursor, CAP / "ui_20_notif_credenciales.png")
    cursor = insert_after(
        cursor,
        "Figura 10.2-1. Aviso de credenciales incorrectas tras un intento de login fallido.",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_02_login.png")
    cursor = insert_after(
        cursor,
        "Figura 10.2-2. Pantalla de login: acceso a recuperación / ticket de gestión de cuenta.",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_19_stripe_error_fondos.png")
    cursor = insert_after(
        cursor,
        "Figura 10.2-3. Error de pago (Stripe modo prueba) mostrado al usuario.",
        size=10,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 10.2 -> {doc_path.name}")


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
