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
    shot = CAP / "ui_14_correo_clase_suspendida.png"
    if not shot.is_file():
        raise SystemExit("Falta ui_14")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "12.1. Correos / SMTP")
    if idx is None:
        raise SystemExit("No 12.1")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "El envío de correo es crítico en Spartum (confirmación de cuenta, reservas, cancelaciones, "
        "recuperación y respuesta a contacto). Se implementa con PHPMailer vía core/helpers/mail_smtp.php "
        "y variables MAIL_* en .env (sin secretos en este documento). El incidente principal se resume "
        "a continuación.",
    )

    cursor = insert_after(cursor, "INC-01 — SMTP HelioHost y rechazo / no entrega (p. ej. Gmail)", size=12, bold=True)
    for b in (
        "Fecha / fase: integración de notificaciones (registro, reservas, recuperación, feedback).",
        "Síntoma: los mensajes no llegaban a bandeja (ni a veces a spam); Gmail u otros destinatarios "
        "rebotaban o rechazaban el envío cuando el SMTP del hosting no estaba listo.",
        "Impacto: alto — bloqueaba requisitos del pliego (confirmación de cuenta, recuperación, avisos) "
        "y la demo pública.",
        "Causa: en HelioHost el correo depende de la configuración del proveedor (servicio SMTP, "
        "permisos, reputación). Solo definir MAIL_* en la app no bastaba si el servidor no autorizaba "
        "el envío; el alumno no tenía acceso root para completar todos los ajustes.",
        "Intentos fallidos: probar solo con PHPMailer y variables de entorno; cambiar puerto/"
        "cifrado (587/tls, etc.) sin que el hosting hubiera habilitado el canal; envíos de prueba "
        "que acababan en rechazo.",
        "Solución: contactar con administración de HelioHost para activar/configurar el correo del "
        "dominio; ajustar MAIL_HOST, MAIL_PORT, MAIL_ENCRYPTION, MAIL_USERNAME / MAIL_PASSWORD y "
        "MAIL_FROM_* en .env; verificar con un envío de prueba. Tras eso, los correos automáticos "
        "del §7.6 funcionaron en el entorno desplegado.",
        "Evidencia / archivos (sin secretos): mail_smtp.php; panel de correo HelioHost; captura de "
        "mensaje enviado (clase suspendida / notificación).",
        "Prevención: en el §9.2 exigir SMTP operativo antes de probar registros; validar con un "
        "correo de prueba; documentar SPF/DKIM si el proveedor lo permite.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(
        cursor,
        "Aprendizaje: en producción el email no es solo código PHPMailer; depende de permisos y "
        "reputación del servidor. HelioHost resolvió hosting + correo, pero exigió coordinación "
        "con el proveedor. Relacionado con el riesgo R1 (§11) y la Issue #12 (§8.8).",
        size=11,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, shot)
    cursor = insert_after(
        cursor,
        "Figura 12.1-1. Ejemplo de correo enviado por la aplicación (notificación de clase / "
        "suspensión) tras dejar operativo el SMTP.",
        size=10,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 12.1 -> {doc_path.name}")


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
