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
IMG_W = 5.4

# id, titulo, tipo, pasos, esperado, obtenido, imagen, pie
CASES = [
    (
        "P01",
        "Login de socio y acceso al panel",
        "Éxito",
        "Acceder a /login con cuenta demo de cliente e iniciar sesión.",
        "El sistema autentica al usuario y muestra el panel del socio (QR / accesos).",
        "Correcto: se accede a /inicioUsuario con sesión de cliente.",
        "ui_03_panel_cliente.png",
        "Figura 8.2-1. P01 — Panel del socio tras login correcto.",
    ),
    (
        "P02",
        "Consulta del horario e inscripciones",
        "Éxito",
        "Desde el área de socio abrir el horario semanal y la lista de actividades inscritas.",
        "Se visualizan clases, plazas/estados y las reservas del usuario.",
        "Correcto: horario y «Mis actividades» muestran datos coherentes con la demo.",
        "ui_05_mis_actividades.png",
        "Figura 8.2-2. P02 — Listado de actividades/reservas del socio.",
    ),
    (
        "P03",
        "Contratación de plan con Stripe (modo prueba)",
        "Éxito",
        "Cancelar plan previo si existe, elegir tarifa en /pago, completar Payment Element con tarjeta de test válida (4242…).",
        "El pago concluye en succeeded y se activa la suscripción; pantalla de éxito.",
        "Correcto: aparece «Pago completado / ¡Todo listo!» y el plan queda activo.",
        "ui_18_stripe_pago_exito.png",
        "Figura 8.2-3. P03 — Resultado de éxito tras pago Stripe en modo prueba.",
    ),
    (
        "P04",
        "Rechazo de pago por tarjeta sin fondos (modo prueba)",
        "Fallo controlado",
        "En /pago iniciar cobro con tarjeta de test de fondos insuficientes (4000…9995) y pulsar pagar.",
        "Stripe rechaza el cobro y se muestra un mensaje claro; no se activa un plan nuevo.",
        "Correcto: mensaje «Tu tarjeta no tiene fondos suficientes…» en el Payment Element.",
        "ui_19_stripe_error_fondos.png",
        "Figura 8.2-4. P04 — Error de pago controlado (saldo insuficiente).",
    ),
    (
        "P05",
        "Correo automático de clase suspendida",
        "Éxito",
        "Provocar o esperar la cancelación por mínimo de inscritos y comprobar la bandeja de correo del destinatario.",
        "Se recibe un email de Spartum avisando de la clase suspendida y el motivo.",
        "Correcto: correo recibido en Gmail con asunto/cuerpo de clase suspendida.",
        "ui_14_correo_clase_suspendida.png",
        "Figura 8.2-5. P05 — Evidencia de correo automático recibido.",
    ),
    (
        "P06",
        "Registro de faltas por el monitor",
        "Éxito",
        "Entrar como monitor, abrir «Mis clases» y marcar/quitar faltas de asistencia sobre inscritos.",
        "La interfaz permite gestionar faltas y reflejar el estado por alumno.",
        "Correcto: listado de sesión con controles de falta operativos.",
        "ui_11_monitor_faltas.png",
        "Figura 8.2-6. P06 — Gestión de faltas en el panel de monitor.",
    ),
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
    missing = [c[6] for c in CASES if not (CAP / c[6]).is_file()]
    if missing:
        raise SystemExit(f"Faltan capturas: {missing}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "8.2. Informe de pruebas (≥5, con capturas)")
    if idx is None:
        raise SystemExit("No se encuentra 8.2")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    intro = (
        "A continuación se documentan seis pruebas representativas realizadas sobre Spartum "
        "(entorno demo / HelioHost y Stripe en modo prueba). Cada caso indica objetivo, pasos, "
        "resultado esperado, resultado obtenido y evidencia gráfica. Se incluyen tanto pruebas "
        "de éxito como un fallo controlado de pago, coherente con la estrategia de prueba y error "
        "descrita en el apartado 8.1."
    )
    cursor = insert_after(cursor, intro)

    # insert in reverse order so chronological order is preserved with addnext
    # Actually insert_after adds after cursor and we advance cursor - forward order is fine
    for case in CASES:
        pid, title, tipo, pasos, esperado, obtenido, img, pie = case
        cursor = insert_after(cursor, f"{pid}. {title} ({tipo})", bold=True)
        cursor = insert_after(cursor, f"Pasos: {pasos}")
        cursor = insert_after(cursor, f"Resultado esperado: {esperado}")
        cursor = insert_after(cursor, f"Resultado obtenido: {obtenido}")
        cursor = insert_image_after(cursor, CAP / img)
        cursor = insert_after(cursor, pie, size=10, italic=True, color=GRAY)

    cursor = insert_after(
        cursor,
        "Conclusión del informe: las seis pruebas superan el mínimo exigido (≥5) y cubren autenticación, "
        "reservas, pagos (éxito y rechazo), notificación por correo y operación del monitor. "
        "Las capturas acreditan el comportamiento observado en el momento de la prueba.",
    )

    doc.save(str(doc_path))
    print(f"OK 8.2 -> {doc_path.name} ({len(CASES)} pruebas)")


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
