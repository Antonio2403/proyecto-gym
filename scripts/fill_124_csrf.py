# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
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


def insert_image_after(paragraph, path: Path, width_inches=5.0):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = 1
    return np


def fill(doc_path: Path) -> None:
    for name in ("ui_02_login.png", "ui_20_notif_credenciales.png"):
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "12.4. Sesiones, CSRF y seguridad")
    if idx is None:
        raise SystemExit("No 12.4")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "La seguridad de sesión combina cookies HttpOnly/SameSite (y Secure en HTTPS), "
        "cabeceras en bootstrap_security.php y protección CSRF en todos los POST del router "
        "(csrf_validate_request en routers/web.php).",
    )

    cursor = insert_after(
        cursor,
        "INC-04 — POST sin token CSRF rechazado (redirección a /404)",
        size=12,
        bold=True,
    )
    for b in (
        "Fecha / fase: pruebas de login y formularios (también automatizadas / fetch sin token).",
        "Síntoma: un POST a /login u otra ruta sin campo csrf_token (o con token caducado) no "
        "ejecutaba la acción; la respuesta era HTTP 419 y redirección a /404 (o JSON de error "
        "en peticiones AJAX). En pruebas parecía un «404 raro» tras enviar el formulario.",
        "Impacto: medio — correcto como defensa, pero confuso al depurar si no se conocía la "
        "política CSRF; formularios o scripts que olvidaban el token fallaban en silencio aparente.",
        "Causa: el wrapper controller() en web.php exige CSRF válido en todo POST. El token se "
        "genera en sesión (csrf_token()) y se expone en meta csrf-token y en inputs hidden; "
        "AJAX debe reenviarlo (admin-datagrid, form-validacion, etc.).",
        "Solución / comportamiento definitivo: mantener el rechazo (no desactivar CSRF). Asegurar "
        "csrf_token en vistas y JS; en JSON devolver mensaje «Sesión caducada…»; el usuario "
        "recarga y reenvía (§10.2). Cookies: session.use_strict_mode, HttpOnly, SameSite=Lax y "
        "Secure si hay HTTPS.",
        "Evidencia: routers/web.php; form_validacion.php; bootstrap_security.php; Issue #10 (§8.8).",
        "Prevención: checklist de formularios con token; no probar POST «a pelo» sin meta/header CSRF.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(
        cursor,
        "Aprendizaje: un 404 tras POST a menudo es la capa CSRF, no una ruta mal definida. "
        "Relacionado con el riesgo R5 (§11).",
        size=11,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_02_login.png")
    cursor = insert_after(
        cursor,
        "Figura 12.4-1. Formulario de login (incluye token CSRF en el POST real de la página).",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_20_notif_credenciales.png")
    cursor = insert_after(
        cursor,
        "Figura 12.4-2. Feedback de seguridad en login (credenciales incorrectas); distinto del "
        "rechazo CSRF, pero parte de la misma capa de acceso.",
        size=10,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 12.4 -> {doc_path.name}")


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
