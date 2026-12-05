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
    for name in ("ui_30_plesk_dominio.png", "ui_31_plesk_archivos.png"):
        if not (CAP / name).is_file():
            raise SystemExit(f"Falta {name}")

    doc = Document(str(doc_path))
    idx = find_heading(doc, "12.2. Despliegue / hosting")
    if idx is None:
        raise SystemExit("No 12.2")
    clear_until_next_heading(doc, idx, next_level_max=3)
    cursor = doc.paragraphs[idx]

    cursor = insert_after(
        cursor,
        "El despliegue público está en HelioHost (Plesk), dominio "
        "https://antoniojesusmora.helioho.st, con Document Root en httpdocs. "
        "Además del SMTP (§12.1), surgieron ajustes de rutas Apache, URL base y cookies HTTPS.",
    )

    cursor = insert_after(
        cursor,
        "INC-02 — Rutas amigables, .htaccess y entorno HTTPS en HelioHost",
        size=12,
        bold=True,
    )
    for b in (
        "Fecha / fase: primer despliegue en hosting y pruebas de login / paneles por URL limpia.",
        "Síntoma: en local (php -S + router.php) las rutas funcionaban; en Apache, /login u otras "
        "rutas podían devolver 404 de Apache si el rewrite o la base de la app no coincidían con "
        "la carpeta real. También hacía falta alinear APP_URL y el comportamiento Secure de las cookies.",
        "Impacto: medio–alto — sin rewrite correcto la app no es usable en producción; mal APP_URL "
        "rompe enlaces de correo y redirecciones.",
        "Causa: Apache necesita RewriteEngine y reescritura a index.php (.htaccess). Si el proyecto "
        "vive en subcarpeta hace falta RewriteBase; en HelioHost el Document Root apunta a httpdocs "
        "(raíz del sitio), así que RewriteBase no aplica o es /. Las cookies Secure / HSTS dependen "
        "de HTTPS real o de APP_TRUST_PROXY si el TLS termina en un proxy (bootstrap_security.php).",
        "Intentos: subir el código sin revisar .htaccess; probar rutas asumiendo el mismo front "
        "controller que el servidor embebido de PHP; confundir rutas de XAMPP (subcarpeta) con "
        "HelioHost (raíz del dominio).",
        "Solución: mantener .htaccess con rewrite a index.php y bloqueo de .env / app / core / vendor; "
        "ajustar APP_URL al dominio HTTPS; en HTTPS activar cookies Secure (y APP_TRUST_PROXY solo "
        "si el panel lo requiere). Comprobar PHP 8.1 en Plesk y que vendor/ e index.php estén en "
        "httpdocs.",
        "Evidencia: .htaccess; core/bootstrap_security.php; panel Plesk (PHP 8.1, Files en httpdocs).",
        "Prevención: checklist del §9.2 (rewrite, APP_URL, HTTPS) antes de dar por cerrado el deploy.",
    ):
        cursor = insert_after(cursor, b, bullet=True)

    cursor = insert_after(
        cursor,
        "Aprendizaje: el mismo código no se comporta igual tras php -S que tras Apache+Plesk. "
        "Documentar Document Root, rewrite y variables APP_* evita 404 y sesiones rotas. "
        "Relacionado con el riesgo R2 (§11).",
        size=11,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_30_plesk_dominio.png")
    cursor = insert_after(
        cursor,
        "Figura 12.2-1. Plesk: dominio activo, PHP 8.1 y herramientas de despliegue (Files, Git, Databases).",
        size=10,
        italic=True,
        color=GRAY,
    )

    cursor = insert_image_after(cursor, CAP / "ui_31_plesk_archivos.png")
    cursor = insert_after(
        cursor,
        "Figura 12.2-2. httpdocs con .htaccess, index.php y estructura del proyecto desplegado.",
        size=10,
        italic=True,
        color=GRAY,
    )

    doc.save(str(doc_path))
    print(f"OK 12.2 -> {doc_path.name}")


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
