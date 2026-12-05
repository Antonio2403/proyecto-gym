# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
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


def fill(doc_path: Path):
    doc = Document(str(doc_path))
    idx = find_heading(doc, "7.6. Emails automáticos (≥3)")
    if idx is None:
        raise SystemExit("No se encuentra 7.6")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "[Nota de redacción — revisable] Este apartado describe los correos automáticos ya implementados "
        "en el momento de redactar la memoria. Puede actualizarse más adelante si se añaden nuevos "
        "envíos (por ejemplo, aviso motivacional por faltas u otros mensajes de negocio).",
        size=11,
        italic=True,
        color=GRAY,
    )

    paragraphs = [
        "El envío de correos en Spartum se centraliza mediante PHPMailer y la función gp_mail_send() "
        "(core/helpers/mail_smtp.php). La configuración SMTP se lee de variables de entorno (MAIL_HOST, "
        "MAIL_PORT, MAIL_USERNAME, MAIL_PASSWORD, MAIL_ENCRYPTION, etc.), sin incrustar secretos en el "
        "código. Los mensajes se generan en HTML y texto plano, con logo embebido cuando procede.",
        "En el alta de socios, UsuarioControlador envía un correo de confirmación de cuenta con un "
        "enlace de activación válido durante 48 horas. Mientras la cuenta no se confirma, el usuario "
        "no puede iniciar sesión como cliente. Si el SMTP no está disponible en local, el sistema puede "
        "activar la cuenta de forma inmediata para facilitar el desarrollo.",
        "Tras una reserva correcta, ReservaActividadServicio dispara un correo breve de confirmación "
        "de plaza al socio. Si el envío falla, el error se registra en el log del servidor sin bloquear "
        "la reserva ya persistida.",
        "La recuperación de acceso contempla varios envíos: RecuperarContrasenaControlador manda el "
        "enlace de restablecimiento de contraseña; y desde el panel de administración, ante un ticket "
        "de recuperación, AdminControlador puede enviar al usuario el código y el enlace seguro "
        "asociados a ese ticket.",
        "En el módulo de contacto, cuando el administrador responde un mensaje de feedback, "
        "FeedbackControlador envía al remitente un correo con la respuesta del centro y un extracto "
        "del mensaje original.",
        "Además, el helper actividad_notificaciones.php automatiza avisos relacionados con el horario "
        "de clases: cambio de horario (con anulación de reserva), cancelación/suspensión de clase, "
        "aviso a inscritos cuando no se alcanza el mínimo de asistencia, y reporte interno a monitor "
        "y administración con el detalle de la cancelación por poca gente.",
    ]
    for text in paragraphs:
        cursor = insert_after(cursor, text)

    cursor = insert_after(cursor, "Correos automáticos implementados (estado actual)", bold=True)
    bullets = [
        "Confirmación de registro / activación de cuenta (enlace con caducidad).",
        "Confirmación de reserva de actividad al socio.",
        "Restablecimiento de contraseña (enlace de recuperación).",
        "Correo de ticket de recuperación desde el panel admin (código + enlace).",
        "Respuesta del administrador a un mensaje de contacto / feedback.",
        "Aviso de cambio de horario de clase (anulación automática de la plaza).",
        "Aviso de clase suspendida / cancelada.",
        "Aviso por no alcanzar el mínimo de inscritos (a socios).",
        "Reporte de cancelación por mínimo a monitor y administración.",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(
        cursor,
        "Con estos envíos se cubre de sobra el requisito de al menos tres correos automáticos. "
        "La lista anterior refleja el estado actual del código y podrá ampliarse si se incorporan "
        "nuevos flujos de notificación en fases posteriores del proyecto.",
        size=12,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 7.6 -> {doc_path.name}")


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
