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
    shot = CAP / "ui_32_phpmyadmin_tablas.png"
    if not shot.is_file():
        raise SystemExit("Falta ui_32")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "12.3. Base de datos / migraciones idempotentes")
    if idx is None:
        raise SystemExit("No 12.3")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "El esquema MySQL crece a lo largo del proyecto (confirmación de email, bloqueos, ofertas, "
        "fisio vinculado a usuario, faltas, QR, etc.). En local y en HelioHost no siempre se puede "
        "reimportar spartum_full_demo.sql desde cero sin perder datos de prueba. Por eso "
        "BasedeDatos::ensureSchemaUpgrades() aplica cambios solo si faltan.",
    )

    cursor = insert_after(
        cursor,
        "INC-03 — Desfase de esquema entre entornos y upgrades idempotentes",
        size=12,
        bold=True,
    )
    for b in (
        "Fecha / fase: evolución continua del modelo (roles fisio, seguridad de cuenta, ofertas, asistencia).",
        "Síntoma / problema: al añadir columnas o índices, una BD antigua (HelioHost o XAMPP) dejaba de "
        "coincidir con el código nuevo: errores SQL por columnas inexistentes, o fallo al reejecutar "
        "ALTER TABLE … ADD COLUMN si la columna ya existía. Reimportar el SQL completo borraba datos demo.",
        "Impacto: medio — bloqueaba funciones nuevas hasta alinear el esquema; riesgo de pérdida de datos "
        "si se optaba por DROP/recrear a ciegas.",
        "Causa: el dump scripts/spartum_full_demo.sql representa un estado «completo», pero el hosting "
        "ya tenía tablas creadas en fases anteriores. Hacía falta un camino de actualización sin destruir datos.",
        "Solución: ensureSchemaUpgrades (app/modelos/database.php) comprueba columnExists / índices en "
        "INFORMATION_SCHEMA antes de cada ALTER o CREATE INDEX; envuelve altas de constraints en try/catch. "
        "Ejemplos: email_confirmado y tokens en usuarios; en_oferta en subscripciones; usuario_id en "
        "fisioterapeutas; asistio en inscripciones; índices únicos de inscripción. Se invoca al abrir la "
        "conexión, de modo que local y HelioHost convergen al desplegar código nuevo.",
        "Evidencia: database.php (ensureSchemaUpgrades); scripts/spartum_full_demo.sql; phpMyAdmin con el "
        "conjunto de tablas resultante en antoniojesusmora_spartum.",
        "Prevención: mantener el SQL demo al día para instalaciones limpias; no depender solo del dump "
        "para upgrades; backup (§9.5) antes de cambios grandes de esquema.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(
        cursor,
        "Aprendizaje: en un TFG/DAW el esquema no es estático. Las migraciones idempotentes evitan el "
        "«funciona en mi XAMPP pero falla en HelioHost». Relacionado con el riesgo R3 (§11).",
        size=11,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, shot)
    cursor = insert_after(
        cursor,
        "Figura 12.3-1. Esquema desplegado en HelioHost (phpMyAdmin): tablas tras carga demo + upgrades.",
        size=10,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 12.3 -> {doc_path.name}")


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
