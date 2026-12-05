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
    for name in (
        "ui_16_stripe_payment_element.png",
        "ui_19_stripe_error_fondos.png",
        "ui_18_stripe_pago_exito.png",
    ):
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "12.5. Pagos Stripe")
    if idx is None:
        raise SystemExit("No 12.5")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Los pagos de planes usan Stripe en modo prueba (Payment Element + PaymentIntent vía "
        "PagoControlador y claves STRIPE_* en .env). Durante las demos aparecieron rechazos "
        "de tarjeta de test y la necesidad de cancelar un plan previo antes de volver a contratar.",
    )

    cursor = insert_after(
        cursor,
        "INC-05 — Stripe test: rechazo de pago y socio con plan ya activo",
        size=12,
        bold=True,
    )
    for b in (
        "Fecha / fase: evidencias de §7.7 / §8.3 y pruebas de contratación en HelioHost.",
        "Síntoma: (1) al pagar con tarjeta de prueba «fondos insuficientes» Stripe devolvía error "
        "y la UI lo mostraba en pantalla; (2) un socio demo con plan VIP activo no podía seguir "
        "el flujo de checkout hasta cancelar la suscripción desde admin.",
        "Impacto: medio — bloqueaba capturas de éxito si no se usaba la tarjeta 4242… o no se "
        "liberaba el plan; el error de fondos, en cambio, es comportamiento esperado de test.",
        "Causa: Stripe test simula fallos reales con números de tarjeta concretos; la regla de "
        "negocio impide contratar otro plan sin gestionar el actual (cancelar desde "
        "/admin/verClientes). Las claves deben ser de modo test y la publishable key estar en la vista.",
        "Solución: documentar tarjetas de prueba (éxito 4242…, fondos insuficientes, etc.); "
        "cancelar plan demo cuando haga falta; mantener Payment Element y crearIntentoPago; "
        "página /pago/exito tras PaymentIntent succeeded.",
        "Evidencia: PagoControlador.php; pagar.php; capturas Payment Element, error y éxito; Issue #11 (§8.8).",
        "Prevención: checklist de demo (cuenta sin plan o plan cancelable + tarjeta test); no mezclar "
        "claves live en el entorno académico.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(
        cursor,
        "Aprendizaje: en modo test los «fallos» de Stripe son parte de la prueba. Hay que separar "
        "error de pasarela (esperado) de error de negocio (plan ya activo). Relacionado con R4 (§11).",
        size=11,
        italic=True,
        color=GRAY,
    )

    figs = [
        ("ui_16_stripe_payment_element.png", "Figura 12.5-1. Payment Element de Stripe en /pago (modo prueba)."),
        ("ui_19_stripe_error_fondos.png", "Figura 12.5-2. Error de fondos insuficientes mostrado al usuario."),
        ("ui_18_stripe_pago_exito.png", "Figura 12.5-3. Pago completado — pantalla de éxito."),
    ]
    for fname, cap in figs:
        cursor = insert_image_after(cursor, CAP / fname)
        cursor = insert_after(cursor, cap, size=10, italic=True, color=GRAY)

    doc.save(str(doc_path))
    print(f"OK 12.5 -> {doc_path.name}")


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
