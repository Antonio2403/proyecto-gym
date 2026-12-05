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

SHOTS = [
    "ui_02_login.png",
    "ui_03_panel_cliente.png",
    "ui_10_monitor_panel.png",
    "ui_08_admin_panel.png",
    "ui_12_fisio_panel.png",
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


def fill(doc_path: Path) -> None:
    for name in SHOTS:
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "10.1. Manual de usuario por rol (cliente, monitor, admin, fisio)")
    if idx is None:
        raise SystemExit("No se encuentra 10.1")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Manual operativo resumido a partir de las rutas y pantallas de Spartum "
        "(https://antoniojesusmora.helioho.st). El acceso común es /login (email o DNI + contraseña). "
        "Tras autenticarse, cada rol llega a su panel. Visitantes sin cuenta pueden ver inicio, "
        "quiénes somos, horario público, contacto y planes.",
    )

    # Acceso
    cursor = insert_after(cursor, "Acceso y cuenta", size=12, bold=True)
    for b in (
        "Entrar: menú «Entrar» → /login. Registro en la pestaña «Crear cuenta» (confirmación por correo).",
        "Perfil y cambio de clave: /cuenta/perfil y /cuenta/cambiar-clave.",
        "Recuperación: /recuperar-contrasena o ticket por DNI; el admin gestiona tickets en /admin/recuperacion-cuenta.",
        "Cerrar sesión: /logout.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_image_after(cursor, CAP / "ui_02_login.png")
    cursor = insert_after(
        cursor,
        "Figura 10.1-1. Pantalla de acceso / registro (/login).",
        size=10,
        italic=True,
        color=GRAY,
    )

    # Cliente
    cursor = insert_after(cursor, "Cliente (socio)", size=12, bold=True)
    cursor = insert_after(
        cursor,
        "Panel: /inicioUsuario. Tareas habituales:",
    )
    for b in (
        "Consultar horario y apuntarse a clases: /usuario/actividades e inscripción.",
        "Ver y cancelar reservas: /usuario/inscripciones/mis-inscripciones; historial en /usuario/actividad.",
        "Contratar o renovar plan con Stripe: /pago.",
        "QR / acceso al centro: /usuario/acceso; registro de faltas: /usuario/faltas.",
        "Fisioterapia (si el plan lo incluye): solicitar y gestionar citas en /usuario/fisio.",
        "Editar datos o solicitar baja: /clientes/editar y /darse-de-baja.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_image_after(cursor, CAP / "ui_03_panel_cliente.png")
    cursor = insert_after(
        cursor,
        "Figura 10.1-2. Panel del cliente (socio).",
        size=10,
        italic=True,
        color=GRAY,
    )

    # Monitor
    cursor = insert_after(cursor, "Monitor", size=12, bold=True)
    cursor = insert_after(cursor, "Panel: /inicioMonitor. Tareas habituales:")
    for b in (
        "Mis clases y pasar lista / faltas: /monitor/mis-clases (marcar falta desde el listado).",
        "CRUD de salas: /monitor/verSalas (crear, editar, eliminar).",
        "Materiales por sala: /monitor/salas/{id}/materiales.",
        "Solicitudes al admin (p. ej. reportes): /monitor/formSolicitud y /monitor/verMisSolicitudes.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_image_after(cursor, CAP / "ui_10_monitor_panel.png")
    cursor = insert_after(
        cursor,
        "Figura 10.1-3. Panel del monitor.",
        size=10,
        italic=True,
        color=GRAY,
    )

    # Admin
    cursor = insert_after(cursor, "Administrador", size=12, bold=True)
    cursor = insert_after(cursor, "Panel: /admin o /inicioAdmin. Tareas habituales:")
    for b in (
        "Clientes: listado AJAX, bloquear/desbloquear, cancelar plan (/admin/verClientes).",
        "Monitores y fisioterapeutas: alta y edición (/admin/verMonitores, /admin/fisioterapeutas).",
        "Planes / suscripciones: /admin/gestionSubscripciones.",
        "Actividades (horarios): /admin/gestionarActividades.",
        "Solicitudes de monitores: aprobar/rechazar en /admin/verSolicitudes.",
        "Feedback de contacto: /admin/feedback (lectura y respuesta por correo).",
        "Tickets de recuperación de cuenta y config. de seguridad: /admin/recuperacion-cuenta, /admin/config-seguridad.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_image_after(cursor, CAP / "ui_08_admin_panel.png")
    cursor = insert_after(
        cursor,
        "Figura 10.1-4. Panel de administración.",
        size=10,
        italic=True,
        color=GRAY,
    )

    # Fisio
    cursor = insert_after(cursor, "Fisioterapeuta", size=12, bold=True)
    cursor = insert_after(cursor, "Panel: /fisio. Tareas habituales:")
    for b in (
        "Ver citas pendientes y confirmadas: /fisio/citas y /fisio/citas/confirmadas.",
        "Confirmar una cita solicitada por el socio (POST /fisio/citas/confirmar).",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_image_after(cursor, CAP / "ui_12_fisio_panel.png")
    cursor = insert_after(
        cursor,
        "Figura 10.1-5. Panel del fisioterapeuta.",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = insert_after(
        cursor,
        "Las cuentas demo por rol están en docs/cuentas_demo.txt. Errores frecuentes: §10.2.",
        size=10,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 10.1 -> {doc_path.name}")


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
