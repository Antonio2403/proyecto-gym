# -*- coding: utf-8 -*-
"""§6.8 Diseño de interfaces: texto + capturas reales de HelioHost."""
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOCS = ROOT / "docs"
CAP = DOCS / "capturas_ui"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
DOC_CU = DOCS / "Memoria_Spartum_cu.docx"

FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)
IMG_W = 5.9

SHOTS = [
    (
        "ui_01_inicio.png",
        "Figura 6.8-1. Página de inicio pública: marca Spartum, mensaje principal y acceso a horario / hazte socio.",
    ),
    (
        "ui_02_login.png",
        "Figura 6.8-2. Acceso unificado (login / registro): identificador por email o DNI/NIE y contraseña.",
    ),
    (
        "ui_03_panel_cliente.png",
        "Figura 6.8-3. Panel del socio: código QR de acceso al centro (entrada/salida) y accesos a horario, fisioterapia y actividades.",
    ),
    (
        "ui_04_horario_cliente.png",
        "Figura 6.8-4. Horario semanal de actividades: filtros por clase, plazas, límite del plan y estados (completa, cancelada, etc.).",
    ),
    (
        "ui_05_mis_actividades.png",
        "Figura 6.8-5. Mis actividades: listado de reservas del socio con opción de cancelar plaza.",
    ),
    (
        "ui_06_planes.png",
        "Figura 6.8-6. Planes / suscripciones: plan activo, comparativa Casual–Premium–VIP y contratación vía Stripe.",
    ),
    (
        "ui_07_mi_actividad.png",
        "Figura 6.8-7. Mi actividad: cronología unificada (reservas, opiniones, plan y faltas de asistencia).",
    ),
    (
        "ui_08_admin_panel.png",
        "Figura 6.8-8. Panel de administración: accesos a módulos, KPIs del centro y ocupantes con QR activo.",
    ),
    (
        "ui_09_admin_actividades.png",
        "Figura 6.8-9. Gestión de actividades (admin): alta/edición/borrado con filtros por sala, monitor y día.",
    ),
    (
        "ui_10_monitor_panel.png",
        "Figura 6.8-10. Panel de monitor: accesos a mis clases, salas y reportes.",
    ),
    (
        "ui_11_monitor_faltas.png",
        "Figura 6.8-11. Mis clases (monitor): control de asistencia; marcar o quitar faltas por inscrito al finalizar la sesión.",
    ),
    (
        "ui_12_fisio_panel.png",
        "Figura 6.8-12. Área profesional del fisioterapeuta: acceso a citas y confirmadas.",
    ),
    (
        "ui_13_fisio_citas.png",
        "Figura 6.8-13. Citas asignadas (fisio): búsqueda avanzada y confirmación de solicitudes de socios.",
    ),
]


def set_run_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color


def find_heading(doc, text):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == text:
            return i
    return None


def clear_until_next_heading(doc, start_idx, next_level_max=2):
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


def insert_after(paragraph, text="", size=12, bold=False, italic=False, color=None):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if text:
        run = np.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def insert_image_after(paragraph, path: Path, width_inches=IMG_W):
    np = insert_after(paragraph, "")
    run = np.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    np.alignment = 1
    return np


def fill(doc_path: Path) -> None:
    missing = [name for name, _ in SHOTS if not (CAP / name).is_file()]
    if missing:
        raise SystemExit(f"Faltan capturas: {missing}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "6.8. Diseño de interfaces")
    if idx is None:
        raise SystemExit("No se encuentra el encabezado 6.8")

    clear_until_next_heading(doc, idx, next_level_max=2)
    h = doc.paragraphs[idx]
    cursor = h

    blocks = [
        (
            "Las interfaces de Spartum se han diseñado como una aplicación web responsive "
            "orientada a cuatro perfiles (cliente/socio, administrador, monitor y fisioterapeuta). "
            "La capa visual combina Tailwind CSS con componentes propios (cabecera, paneles bento, "
            "tablas de gestión y formularios de autenticación). La tipografía y la paleta "
            "(azul marino + acento naranja) refuerzan la marca del centro."
        ),
        (
            "El acceso público muestra la propuesta del gimnasio y el CTA de alta. El login unifica "
            "inicio de sesión y registro: el socio puede identificarse por email o DNI/NIE. Tras "
            "autenticarse, cada rol recibe un panel distinto con las operaciones permitidas."
        ),
        (
            "En el área de socio destacan: (1) el panel con QR de acceso al centro (entrada/salida), "
            "(2) el horario semanal de clases con control de plazas y límites del plan, "
            "(3) la gestión de reservas, (4) la contratación/consulta de planes con Stripe y "
            "(5) la cronología «Mi actividad», que incluye faltas registradas por el monitor."
        ),
        (
            "El administrador dispone de un panel con KPIs (planes activos, ocupación, cancelaciones, "
            "fisioterapia y personas dentro del centro vía QR) y módulos CRUD (clientes, actividades, "
            "suscripciones, salas, fisios, reportes, tickets y seguridad). El monitor gestiona sus "
            "sesiones y marca faltas de asistencia. El fisioterapeuta confirma o filtra citas "
            "solicitadas por socios con plan que incluye fisioterapia."
        ),
        (
            "Las capturas siguientes corresponden al despliegue en HelioHost "
            "(https://antoniojesusmora.helioho.st) con cuentas de demo, tomadas durante la redacción "
            "de esta memoria."
        ),
    ]

    for text in blocks:
        cursor = insert_after(cursor, text)

    for fname, caption in SHOTS:
        path = CAP / fname
        cursor = insert_image_after(cursor, path)
        cursor = insert_after(cursor, caption, size=10, italic=True, color=GRAY)

    doc.save(str(doc_path))
    print(f"OK §6.8 → {doc_path.name} ({len(SHOTS)} capturas)")


def main():
    fill(DOC)
    try:
        shutil.copy2(DOC, DOC_CU)
        print(f"Sync → {DOC_CU.name}")
    except PermissionError:
        print(f"AVISO: no se pudo copiar a {DOC_CU.name} (¿abierto en Word?)")


if __name__ == "__main__":
    main()
