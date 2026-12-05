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


def fill_section(doc: Document, heading: str, paragraphs: list, next_level=3) -> None:
    idx = find_heading(doc, heading)
    if idx is None:
        raise SystemExit(f"No se encuentra {heading}")
    clear_until_next_heading(doc, idx, next_level_max=next_level)
    cursor = doc.paragraphs[idx]
    for item in paragraphs:
        if isinstance(item, dict):
            cursor = insert_after(cursor, **item)
        else:
            cursor = insert_after(cursor, item)


def fill(doc_path: Path) -> None:
    doc = Document(str(doc_path))

    # Intro bajo 13 (antes de 13.1)
    idx0 = find_heading(doc, "13. Conclusiones")
    if idx0 is None:
        raise SystemExit("No 13")
    clear_until_next_heading(doc, idx0, next_level_max=2)
    cursor = doc.paragraphs[idx0]
    insert_after(
        cursor,
        "Este apartado cierra el proyecto Spartum: en qué medida se han cumplido los objetivos, "
        "qué se desvió del plan, qué líneas quedan abiertas y una valoración personal del proceso.",
    )

    fill_section(
        doc,
        "13.1. Consecución de objetivos",
        [
            "Spartum cumple el núcleo del pliego y de los objetivos de negocio planteados para un "
            "gimnasio digitalizado en Lepe:",
            {"text": "Aplicación pública en HelioHost (HTTPS) con stack PHP MVC, MySQL y Tailwind.", "bullet": True},
            {"text": "Roles diferenciados (admin, monitor, cliente, fisio) y CRUD suficientes (§9.6 / §8.7).", "bullet": True},
            {"text": "Flujos críticos: registro con email, reserva de clases, pago de planes con Stripe test, fisioterapia.", "bullet": True},
            {"text": "Calidad documentada: pruebas (§8), accesibilidad básica, encuesta piloto, incidencias reales (§12).", "bullet": True},
            {"text": "Entrega reproducible: GitHub, scripts SQL demo, manual de despliegue (§9).", "bullet": True},
            "En conjunto se considera alcanzado el objetivo general: disponer de una web usable, "
            "desplegada y demostrable, alineada con los RA del ciclo DAW.",
        ],
        next_level=3,
    )

    fill_section(
        doc,
        "13.2. Desviaciones respecto al plan",
        [
            "El Gantt (oct–dic 2026, 16 épicas) marcaba fases de implementación, testeo y documentación. "
            "Las principales desviaciones han sido:",
            {"text": "Correo SMTP: más esfuerzo y dependencia de HelioHost de lo previsto (§12.1); retrasó demos de registro/avisos.", "bullet": True},
            {"text": "Migración a Tailwind y build CSS: trabajo extra de UI y disciplina de recompilar antes de desplegar (§12.6).", "bullet": True},
            {"text": "Algunas épicas del Gantt (p. ej. fisio o documentación formal) quedaron «en curso» o se cerraron más tarde al priorizar despliegue, pagos y memoria.", "bullet": True},
            {"text": "Gestión de tareas: se usó GitHub Issues en lugar de un tablero Trello dedicado (§8.8); §5.4 queda como mejora documental.", "bullet": True},
            "No invalidan el resultado: el producto está operativo; las desviaciones se reflejan en el §12 y en la planificación (§5).",
        ],
        next_level=3,
    )

    fill_section(
        doc,
        "13.3. Líneas futuras",
        [
            "Mejoras naturales si el sistema se mantuviera en producción real:",
            {"text": "Stripe en modo live, webhooks de pago y facturación más completa.", "bullet": True},
            {"text": "Exportación de listados/informes (CSV/PDF) — hoy no aplica (§10.4).", "bullet": True},
            {"text": "Refuerzo de correo (SPF/DKIM) y monitorización de entregabilidad.", "bullet": True},
            {"text": "Ampliación de notificaciones y panel de KPIs del centro.", "bullet": True},
            {"text": "Formalizar Trello/Projects y CI (tests automáticos, build CSS en pipeline).", "bullet": True},
            {"text": "Auditoría WCAG más profunda y, si procede, app móvil o PWA.", "bullet": True},
        ],
        next_level=3,
    )

    fill_section(
        doc,
        "13.4. Valoración personal",
        [
            "El proyecto me ha permitido integrar en un solo producto lo trabajado en el ciclo DAW: "
            "PHP orientado a un MVC propio, MySQL, front con Tailwind, pagos con Stripe y despliegue "
            "real en HelioHost. Lo más exigente no fue una sola pantalla, sino hacer que registro, "
            "reservas, roles y correo funcionaran juntos en un hosting compartido.",
            "Destaco el aprendizaje sobre incidentes de producción (SMTP, rewrite, CSRF, esquema "
            "idempotente): la memoria del §12 refleja problemas reales, no solo teoría. También "
            "valoro haber dejado la aplicación demostrable con datos demo y documentación de "
            "usuario e implantación.",
            "Como mejora personal, en un siguiente proyecto planificaría antes el correo y el "
            "pipeline de CSS, y cerraría antes la gestión formal de tareas. En conjunto, considero "
            "Spartum un cierre coherente del ciclo: útil, desplegado y alineado con el pliego.",
        ],
        next_level=2,
    )

    doc.save(str(doc_path))
    print(f"OK §13 -> {doc_path.name}")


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
