# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"


def set_run_font(run, size=12, bold=False, italic=False):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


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


def insert_after(paragraph, text="", size=12, bold=False, bullet=False):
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
        set_run_font(run, size=size, bold=bold)
    np.paragraph_format.space_after = Pt(4)
    np.paragraph_format.line_spacing = 1.15
    return np


def fill(doc_path: Path):
    doc = Document(str(doc_path))
    idx = find_heading(doc, "7.7. Pagos con Stripe")
    if idx is None:
        raise SystemExit("No se encuentra 7.7")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    paragraphs = [
        "Spartum integra Stripe para la contratacion online de planes de suscripcion. El objetivo es permitir que un socio autenticado elija una tarifa del catalogo, complete el pago de forma segura y, solo si el cobro resulta correcto, active su plan en base de datos. Las claves publicas y privadas se cargan desde variables de entorno (STRIPE_PUBLISHABLE_KEY y STRIPE_SECRET_KEY), sin incluir secretos en el codigo fuente.",
        "El flujo comienza en la vista /pago (frontend/pago/pagar.php). Ahi se muestran los planes disponibles y, si el usuario ya tiene suscripcion activa, se informa de su plan vigente. Al pulsar contratar, JavaScript realiza una peticion AJAX POST a /pago/crear-intento con el identificador de la suscripcion elegida y el token CSRF.",
        "En servidor, PagoControlador::crearIntentoPago() comprueba que el usuario sea cliente, que no tenga ya un plan activo y que la suscripcion exista y este disponible. A continuacion crea un PaymentIntent de Stripe en euros, con el importe del plan en centimos y metadatos (usuario_id y subscripcion_id). La respuesta JSON incluye el clientSecret, con el que el navegador monta el Payment Element de Stripe.js.",
        "Cuando el usuario confirma el pago, Stripe redirige a /pago/exito con el identificador del PaymentIntent. En esa ruta el servidor vuelve a consultar Stripe, verifica que el estado sea succeeded, que el pago pertenezca al usuario de la sesion, que el importe y la moneda coincidan con el plan, y que no se duplique un alta si ya existia suscripcion activa. Solo entonces se registra cliente_subscripcion, se guarda una etiqueta del metodo de pago (tarjeta, Apple Pay, etc.) y se muestra la pantalla de exito.",
        "Si el usuario abandona el proceso, la aplicacion dispone de /pago/cancelado. Ademas, reglas de negocio como la imposibilidad de contratar un segundo plan mientras el actual sigue vigente, o el control de ofertas con fecha limite, se aplican tanto al crear el intento como al confirmar el pago.",
        "En conjunto, Stripe aporta la capa de cobro y Spartum mantiene el control de negocio: catalogo de planes, activacion de suscripcion, asociacion al cliente y coherencia entre lo pagado y lo contratado. El diagrama de secuencia del caso de uso de pago (apartado 6.4) resume este mismo recorrido entre navegador, aplicacion y Stripe.",
    ]
    for text in paragraphs:
        # Fix accents that I stripped - rewrite with proper Spanish
        pass

    # rewrite with proper accents
    paragraphs = [
        "Spartum integra Stripe para la contratación online de planes de suscripción. El objetivo es permitir que un socio autenticado elija una tarifa del catálogo, complete el pago de forma segura y, solo si el cobro resulta correcto, active su plan en base de datos. Las claves públicas y privadas se cargan desde variables de entorno (STRIPE_PUBLISHABLE_KEY y STRIPE_SECRET_KEY), sin incluir secretos en el código fuente.",
        "El flujo comienza en la vista /pago (frontend/pago/pagar.php). Ahí se muestran los planes disponibles y, si el usuario ya tiene suscripción activa, se informa de su plan vigente. Al pulsar contratar, JavaScript realiza una petición AJAX POST a /pago/crear-intento con el identificador de la suscripción elegida y el token CSRF.",
        "En servidor, PagoControlador::crearIntentoPago() comprueba que el usuario sea cliente, que no tenga ya un plan activo y que la suscripción exista y esté disponible. A continuación crea un PaymentIntent de Stripe en euros, con el importe del plan en céntimos y metadatos (usuario_id y subscripcion_id). La respuesta JSON incluye el clientSecret, con el que el navegador monta el Payment Element de Stripe.js.",
        "Cuando el usuario confirma el pago, Stripe redirige a /pago/exito con el identificador del PaymentIntent. En esa ruta el servidor vuelve a consultar Stripe, verifica que el estado sea succeeded, que el pago pertenezca al usuario de la sesión, que el importe y la moneda coincidan con el plan, y que no se duplique un alta si ya existía suscripción activa. Solo entonces se registra cliente_subscripcion, se guarda una etiqueta del método de pago (tarjeta, Apple Pay, etc.) y se muestra la pantalla de éxito.",
        "Si el usuario abandona el proceso, la aplicación dispone de /pago/cancelado. Además, reglas de negocio como la imposibilidad de contratar un segundo plan mientras el actual sigue vigente, o el control de ofertas con fecha límite, se aplican tanto al crear el intento como al confirmar el pago.",
        "En conjunto, Stripe aporta la capa de cobro y Spartum mantiene el control de negocio: catálogo de planes, activación de suscripción, asociación al cliente y coherencia entre lo pagado y lo contratado. El diagrama de secuencia del caso de uso de pago (apartado 6.4) resume este mismo recorrido entre navegador, aplicación y Stripe.",
    ]
    for text in paragraphs:
        cursor = insert_after(cursor, text)

    cursor = insert_after(cursor, "Pasos del flujo de pago", bold=True)
    bullets = [
        "El socio autenticado entra en /pago y elige un plan del catálogo.",
        "El frontend pide a /pago/crear-intento la creación de un PaymentIntent.",
        "El servidor valida rol, plan y ausencia de suscripción activa; Stripe devuelve clientSecret.",
        "Stripe.js monta el Payment Element y el usuario completa el cobro.",
        "Tras succeeded, /pago/exito valida metadatos e importe y activa cliente_subscripcion.",
        "Si se cancela, /pago/cancelado permite volver a intentarlo.",
    ]
    for b in bullets:
        cursor = insert_after(cursor, b, bullet=True)

    doc.save(str(doc_path))
    print(f"OK 7.7 -> {doc_path.name}")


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
