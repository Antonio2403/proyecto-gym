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
    "ui_30_plesk_dominio.png",
    "ui_31_plesk_archivos.png",
    "ui_33_plesk_databases_import.png",
    "ui_32_phpmyadmin_tablas.png",
    "ui_24_a11y_botones_inicio.png",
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


def insert_image_after(paragraph, path: Path, width_inches=5.2):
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
    idx = find_heading(doc, "9.2. Manual técnico de despliegue")
    if idx is None:
        raise SystemExit("No se encuentra 9.2")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "Procedimiento seguido para publicar Spartum en HelioHost (Plesk), dominio "
        "https://antoniojesusmora.helioho.st. Los requisitos previos están en el §9.1. "
        "No se incluyen contraseñas ni claves API.",
    )

    cursor = insert_after(cursor, "Pasos en HelioHost (Plesk)", size=12, bold=True)
    for step in (
        "1. Crear / seleccionar el dominio y comprobar PHP ≥ 8.1 (en el panel: 8.1.27).",
        "2. Subir el código a httpdocs (Git o File Manager): index.php, .htaccess, app/, core/, vendor/, etc.",
        "3. Instalar dependencias con Composer en el servidor (o subir la carpeta vendor ya generada).",
        "4. Crear la base de datos MariaDB/MySQL y el usuario asociado en Plesk → Databases.",
        "5. Importar el volcado SQL (Import dump o phpMyAdmin) — p. ej. scripts/spartum_full_demo.sql.",
        "6. Crear el fichero .env / env en el servidor (APP_URL, DB_*, MAIL_*, Stripe test) fuera de Git.",
        "7. Verificar .htaccess (rewrite a index.php) y acceso HTTPS.",
        "8. Probar: página de inicio, login demo, correo y un pago en modo test.",
    ):
        cursor = insert_after(cursor, step, bullet=True)

    cursor = insert_after(cursor, "Despliegue local (resumen)", size=12, bold=True)
    for step in (
        "composer install",
        "Configurar .env con BD local y SMTP/Stripe de prueba.",
        "Importar el mismo SQL en MySQL local.",
        "php -S localhost:8000 router.php",
    ):
        cursor = insert_after(cursor, step, bullet=True)

    cursor = insert_after(cursor, "Evidencias", size=12, bold=True)

    figs = [
        ("ui_30_plesk_dominio.png", "Figura 9.2-1. Panel Plesk del dominio (PHP 8.1, Files, Databases, Git)."),
        ("ui_31_plesk_archivos.png", "Figura 9.2-2. File Manager: código del proyecto en httpdocs."),
        ("ui_33_plesk_databases_import.png", "Figura 9.2-3. Bases de datos Plesk: phpMyAdmin e Import dump."),
        ("ui_32_phpmyadmin_tablas.png", "Figura 9.2-4. phpMyAdmin: tablas de antoniojesusmora_spartum tras la importación."),
        ("ui_24_a11y_botones_inicio.png", "Figura 9.2-5. Comprobación final: inicio público en HTTPS."),
    ]
    for fname, cap in figs:
        cursor = insert_image_after(cursor, CAP / fname, width_inches=5.1)
        cursor = insert_after(cursor, cap, size=10, italic=True, color=GRAY)

    doc.save(str(doc_path))
    print(f"OK 9.2 -> {doc_path.name}")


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
