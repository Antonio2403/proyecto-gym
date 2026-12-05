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
DOCS = ROOT / "docs"
CAP = DOCS / "capturas_ui"
DOC = DOCS / "Memoria_Spartum_relleno.docx"
DOC_CU = DOCS / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)
IMG_W = 5.6

SHOTS = [
    ("ui_01_inicio.png", "Figura 7.10-1. Despliegue público en HelioHost: página de inicio de Spartum."),
    ("ui_14_correo_clase_suspendida.png", "Figura 7.10-2. Evidencia de correo automático: aviso de clase suspendida por no alcanzar el mínimo de inscritos (Gmail)."),
    ("ui_16_stripe_payment_element.png", "Figura 7.10-3. Evidencia de pago con Stripe: formulario Payment Element (tarjeta y métodos disponibles) en modo prueba."),
    ("ui_18_stripe_pago_exito.png", "Figura 7.10-4. Evidencia de pago completado: pantalla de éxito tras activar la suscripción."),
    ("ui_19_stripe_error_fondos.png", "Figura 7.10-5. Evidencia de rechazo de pago en modo prueba: tarjeta sin fondos suficientes (mensaje de Stripe)."),
    ("ui_15_planes_stripe_contexto.png", "Figura 7.10-6. Pantalla de planes / suscripciones con mención explícita al pago seguro con Stripe."),
    ("ui_17_responsive_movil.png", "Figura 7.10-7. Evidencia responsive: misma aplicación en viewport móvil (menú hamburguesa y layout adaptado)."),
    ("ui_08_admin_panel.png", "Figura 7.10-8. Evidencia de panel de administración desplegado (KPIs y módulos operativos)."),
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


def fill(doc_path: Path):
    missing = [n for n, _ in SHOTS if not (CAP / n).is_file()]
    if missing:
        raise SystemExit(f"Faltan capturas: {missing}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "7.10. Evidencias (capturas)")
    if idx is None:
        raise SystemExit("No se encuentra 7.10")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paras = [
        "Este apartado recoge evidencias visuales de la implementación descrita en el punto 7. Las capturas corresponden al despliegue público en HelioHost y a procesos reales de la aplicación (correo automático, contratación con Stripe, interfaz responsive y panel de administración).",
        "No se reproducen aquí todas las pantallas del sistema —ya documentadas en el apartado 6.8—, sino una selección orientada a acreditar el stack, el despliegue y los módulos críticos de implementación.",
    ]
    for t in paras:
        cursor = insert_after(cursor, t)

    for fname, caption in SHOTS:
        cursor = insert_image_after(cursor, CAP / fname)
        cursor = insert_after(cursor, caption, size=10, italic=True, color=GRAY)

    doc.save(str(doc_path))
    print(f"OK 7.10 -> {doc_path.name} ({len(SHOTS)} capturas)")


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
