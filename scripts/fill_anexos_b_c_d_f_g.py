# -*- coding: utf-8 -*-
"""Anexos B, C, D, F, G (+ cierre breve Anexo A si hace falta)."""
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
DOCS = ROOT / "docs"
CAP = DOCS / "capturas_ui"
FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)

CAP_INDEX = [
    ("ui_01_inicio.png", "Inicio público"),
    ("ui_02_login.png", "Login / registro"),
    ("ui_03_panel_cliente.png", "Panel cliente"),
    ("ui_04_horario_cliente.png", "Horario / reservas"),
    ("ui_08_admin_panel.png", "Panel admin"),
    ("ui_10_monitor_panel.png", "Panel monitor"),
    ("ui_12_fisio_panel.png", "Panel fisio"),
    ("ui_14_correo_clase_suspendida.png", "Correo enviado"),
    ("ui_16_stripe_payment_element.png", "Stripe Payment Element"),
    ("ui_18_stripe_pago_exito.png", "Pago OK"),
    ("ui_19_stripe_error_fondos.png", "Error Stripe"),
    ("ui_21_responsive_pc.png", "Responsive PC"),
    ("ui_22_responsive_tablet.png", "Responsive tablet"),
    ("ui_23_responsive_movil_inicio.png", "Responsive móvil"),
    ("ui_30_plesk_dominio.png", "Plesk dominio"),
    ("ui_31_plesk_archivos.png", "Plesk archivos"),
    ("ui_32_phpmyadmin_tablas.png", "phpMyAdmin"),
    ("ui_34_github_repo.png", "Repositorio GitHub"),
]

PRUEBAS = [
    ["P1", "Login correcto / incorrecto", "OK / error flash", "§8.2 / Fig. 10.2-1"],
    ["P2", "Registro + confirmación email", "Cuenta pendiente → activa", "§7.6 / §12.1"],
    ["P3", "Reserva de clase con plan", "Inscripción creada", "§8.2"],
    ["P4", "Pago Stripe test (4242…)", "PaymentIntent OK + /pago/exito", "Fig. 12.5-1/3"],
    ["P5", "Pago Stripe fondos insuficientes", "Error en UI", "Fig. 12.5-2"],
    ["P6", "Responsive PC/tablet/móvil", "Menú y layout correctos", "Fig. 8.4-1…3"],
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


def clear_until_next_heading(doc, start_idx, next_level_max=2):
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


def insert_image_after(paragraph, path: Path, width=5.0):
    np = insert_after(paragraph, "")
    np.add_run().add_picture(str(path), width=Inches(width))
    np.alignment = 1
    return np


def add_table_after(paragraph, headers, rows, hs=9, cs=8):
    doc = paragraph.part.document
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        set_run_font(cell.paragraphs[0].add_run(h), size=hs, bold=True)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ""
            set_run_font(cell.paragraphs[0].add_run(str(val)), size=cs)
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


def fill_section(doc, heading, builder, next_level=2):
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit(f"Falta {heading}")
    clear_until_next_heading(doc, idx, next_level_max=next_level)
    builder(doc.paragraphs[idx])


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))

    # ——— B ———
    def b_b(c):
        c = insert_after(
            c,
            "Recopilación de diagramas elaborados en el §6 y del Gantt (§5.3). "
            "Los ficheros fuente están en docs/.",
        )
        figs = [
            (DOCS / "diagrama_casos_uso_Spartum.png", "Figura B-1. Diagrama de casos de uso (§6.2)."),
            (DOCS / "diagrama_clases_Spartum.png", "Figura B-2. Diagrama de clases (§6.3)."),
            (DOCS / "secuencia_CU04_reserva.png", "Figura B-3. Secuencia CU04 — reserva (§6.4)."),
            (DOCS / "secuencia_CU03_pago_stripe.png", "Figura B-4. Secuencia CU03 — pago Stripe (§6.4)."),
            (DOCS / "diagrama_ER_Spartum.png", "Figura B-5. Modelo E/R (§6.5)."),
        ]
        for path, cap in figs:
            if not path.is_file():
                c = insert_after(c, f"[Falta archivo: {path.name}]", size=10, italic=True, color=GRAY)
                continue
            c = insert_image_after(c, path, 5.2)
            c = insert_after(c, cap, size=10, italic=True, color=GRAY)
        c = insert_after(
            c,
            "Gantt: docs/Gant_Sanchez_Mora_AntonioJesus_ver07.xlsx (no se incrusta el libro Excel completo; "
            "resumen de fases en §5.3 y §5.6).",
            size=11,
        )
        return c

    # ——— C ———
    def b_c(c):
        c = insert_after(
            c,
            "Índice de capturas principales usadas en la memoria (carpeta docs/capturas_ui/). "
            "El resto de ui_*.png complementan evidencias de §6.8, §7.10 y §8–§12.",
        )
        rows = [[fn, desc, "docs/capturas_ui/"] for fn, desc in CAP_INDEX if (CAP / fn).is_file()]
        add_table_after(c, ["Archivo", "Contenido", "Ubicación"], rows, hs=8, cs=8)
        c = para_after_table(c)
        # sample collage of 2 key shots
        for fn, cap in (
            ("ui_01_inicio.png", "Figura C-1. Ejemplo: inicio público."),
            ("ui_08_admin_panel.png", "Figura C-2. Ejemplo: panel de administración."),
        ):
            if (CAP / fn).is_file():
                c = insert_image_after(c, CAP / fn, 4.8)
                c = insert_after(c, cap, size=10, italic=True, color=GRAY)
        return c

    # ——— D ———
    def b_d(c):
        c = insert_after(
            c,
            "Ampliación del informe de pruebas del §8.2. Estrategia: prueba y error + casos "
            "manuales documentados (§8.1). Resumen de casos representativos:",
        )
        add_table_after(c, ["ID", "Caso", "Resultado", "Evidencia"], PRUEBAS, hs=8, cs=8)
        c = para_after_table(c)
        c = insert_after(
            c,
            "También se verificaron accesibilidad básica (§8.5), encuesta piloto (§8.6 / Anexo E) "
            "e incidencias reales (§12). No se dispone de batería automatizada PHPUnit en este entrega.",
            size=11,
        )
        return c

    # ——— F ———
    def b_f(c):
        c = insert_after(
            c,
            "Detalle presupuestario coherente con el §4.2 (entorno académico / demo):",
        )
        rows = [
            ["Hosting HelioHost (+ correo)", "1", "~5 €", "Pago único del plan usado"],
            ["Dominio propio", "0", "0 €", "Subdominio *.helioho.st"],
            ["Stripe (test)", "—", "0 €", "Sin comisiones reales"],
            ["GitHub", "1", "0 €", "Plan free"],
            ["Licencias IDE / XAMPP", "—", "0 €", "Herramientas libres / alumno"],
            ["TOTAL orientativo demo", "", "~5 €", "Sin coste de desarrollo monetizado"],
        ]
        add_table_after(c, ["Partida", "Cant.", "Importe", "Notas"], rows, hs=8, cs=8)
        c = para_after_table(c)
        return insert_after(
            c,
            "Financiación: recursos propios (§4.4). En explotación real habría que añadir dominio, "
            "plan de hosting superior, comisiones Stripe live y posibles costes legales (LSSI/RGPD).",
            size=11,
        )

    # ——— G ———
    def b_g(c):
        c = insert_after(c, "G.1 Protección de datos (RGPD)", size=12, bold=True)
        c = insert_after(
            c,
            "Spartum trata datos personales de socios y personal (nombre, DNI/NIE, email, teléfono, "
            "actividad de reservas/pagos). Responsable: el titular del centro / del proyecto académico "
            "en el entorno de demo. Finalidad: gestión de la relación con el gimnasio (cuenta, reservas, "
            "cobros test, comunicaciones). Base jurídica orientativa: ejecución de medidas precontractuales/"
            "contractuales y, en su caso, consentimiento (cookies, marketing). Los datos se alojan en "
            "HelioHost (UE/proveedor del hosting) y no se ceden a terceros salvo Stripe (pagos) y el "
            "proveedor SMTP. Conservación: mientras la cuenta esté activa y los plazos legales aplicables. "
            "Derechos ARCO-POL: contacto vía formulario / email del centro. Medidas técnicas: HTTPS, "
            "contraseñas hasheadas, CSRF, .env fuera de Git, roles.",
        )
        c = insert_after(c, "G.2 Cookies", size=12, bold=True)
        c = insert_after(
            c,
            "La web usa cookies técnicas de sesión (imprescindibles) y, en su caso, preferencias "
            "(p. ej. aceptación de cookies). El visitante recibe aviso y puede aceptar el uso "
            "conforme al banner implementado. No se documenta aquí un uso intensivo de analítica de terceros.",
        )
        c = insert_after(c, "G.3 Accesibilidad", size=12, bold=True)
        c = insert_after(
            c,
            "Se ha aplicado una revisión WCAG 2.1 básica (§8.5). No constituye auditoría formal ni "
            "certificación AA completa.",
        )
        c = insert_after(c, "G.4 PRL (prevención de riesgos laborales)", size=12, bold=True)
        c = insert_after(
            c,
            "El desarrollo se realiza en puesto de trabajo con pantallas: riesgos ergonómicos y "
            "fatiga visual habituales. Medidas: pausas, iluminación adecuada y mobiliario correcto. "
            "No hay manipulación de maquinaria industrial en este proyecto software.",
        )
        return insert_after(
            c,
            "Nota: textos orientativos para la memoria académica. Antes de explotación comercial "
            "deben revisarse con asesoría legal y publicarse política de privacidad / aviso legal completos.",
            size=10,
            italic=True,
            color=GRAY,
        )

    fill_section(doc, "Anexo B. Diagramas (UML, E/R, Gantt)", b_b)
    fill_section(doc, "Anexo C. Capturas de pantallas", b_c)
    fill_section(doc, "Anexo D. Informe de pruebas completo", b_d)
    fill_section(doc, "Anexo F. Presupuesto / financiación", b_f)
    fill_section(doc, "Anexo G. Documento legal (RGPD, cookies, PRL)", b_g)

    # Anexo A: solo nota de cierre si no está ya muy largo — append tip before B
    idx_a = find_heading(doc, "Anexo A. Casos de uso detallados")
    idx_b = find_heading(doc, "Anexo B. Diagramas (UML, E/R, Gantt)")
    if idx_a is not None and idx_b is not None:
        # insert note before B without clearing A
        cursor = doc.paragraphs[idx_b]
        # add before B by inserting after previous sibling content - use previous paragraph
        prev = cursor._element.getprevious()
        if prev is not None:
            # create note paragraph before B
            new_el = OxmlElement("w:p")
            cursor._element.addprevious(new_el)
            np = Paragraph(new_el, cursor._parent)
            run = np.add_run(
                "Los CU02 y CU05–CU14 se detallan arriba; los críticos CU01, CU03 y CU04 están en §6.1.2."
            )
            set_run_font(run, size=10, italic=True, color=GRAY)

    doc.save(str(doc_path))
    print(f"OK Anexos B/C/D/F/G -> {doc_path.name}")


if __name__ == "__main__":
    try:
        fill(DOC)
        try:
            shutil.copy2(DOC, DOC_CU)
            print(f"Sync -> {DOC_CU.name}")
        except PermissionError:
            print("AVISO: no sync cu")
    except PermissionError:
        fill(DOC_CU)
        print("Escrito en _cu")
