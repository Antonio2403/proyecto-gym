# -*- coding: utf-8 -*-
"""Restaura bibliografía y regenera el campo TOC."""
from __future__ import annotations

import shutil
import sys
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

REFS = [
    "PHP Documentation. PHP Manual. https://www.php.net/docs.php",
    "MySQL / MariaDB Documentation. https://dev.mysql.com/doc/ / https://mariadb.com/kb/",
    "Stripe Docs — Payments / Payment Intents. https://stripe.com/docs",
    "PHPMailer. https://github.com/PHPMailer/PHPMailer",
    "Tailwind CSS Documentation. https://tailwindcss.com/docs",
    "Bramus Router. https://github.com/bramus/router",
    "HelioHost / Plesk — documentación de hosting y correo del proveedor.",
    "W3C. Web Content Accessibility Guidelines (WCAG) 2.1.",
    "Reglamento (UE) 2016/679 (RGPD) — protección de datos personales.",
    "Materiales y guías del ciclo formativo DAW (CFGS) — requisitos RA1–RA4 / normas de proyecto.",
    "GitHub Docs. https://docs.github.com/",
]


def set_run_font(run, size=12, italic=False):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.italic = italic


def insert_after(paragraph, text, *, bullet=False, size=12, italic=False):
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    run = np.add_run(text)
    set_run_font(run, size=size, italic=italic)
    if bullet:
        try:
            np.style = "List Bullet"
        except Exception:
            pass
    np.paragraph_format.space_after = Pt(2)
    return np


def find_heading(doc, text):
    for p in doc.paragraphs:
        if p.text.strip() == text:
            return p
    return None


def main():
    doc = Document(str(DOC))
    h = find_heading(doc, "15. Bibliografía")
    if h is None:
        raise SystemExit("No bibliografía")

    # ¿ya hay refs?
    nxt = h._element.getnext()
    has = False
    while nxt is not None and nxt.tag == qn("w:p"):
        t = "".join(n.text or "" for n in nxt.iter(qn("w:t"))).strip()
        pPr = nxt.find(qn("w:pPr"))
        style = ""
        if pPr is not None:
            ps = pPr.find(qn("w:pStyle"))
            if ps is not None:
                style = ps.get(qn("w:val")) or ""
        if "Heading" in style or style in ("1", "2", "Ttulo1", "Ttulo2"):
            break
        if t:
            has = True
            break
        nxt = nxt.getnext()

    if not has:
        c = insert_after(
            h,
            "Referencias utilizadas o consultadas durante el desarrollo y la redacción "
            "(normativa, documentación técnica y recursos del ciclo):",
        )
        for r in reversed(REFS):
            insert_after(c, r, bullet=True)
        print("Bibliografía restaurada")
    else:
        print("Bibliografía ya tenía contenido")

    # TOC
    sys.path.insert(0, str(ROOT / "scripts"))
    from add_toc_pagination import rebuild_index_and_pagination

    rebuild_index_and_pagination(doc)

    try:
        doc.save(str(DOC))
        print("Saved", DOC)
        shutil.copy2(DOC, DOC_CU)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED", DOC_CU)

    # Intentar actualizar campos con Word si está instalado
    try:
        import win32com.client  # type: ignore

        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        path = str(DOC.resolve())
        d = word.Documents.Open(path)
        d.Fields.Update()
        # TOC fields
        for toc in d.TablesOfContents:
            toc.Update()
        d.Save()
        d.Close()
        word.Quit()
        print("TOC actualizado con Word COM")
        shutil.copy2(DOC, DOC_CU)
    except Exception as e:
        print("AVISO: no se pudo actualizar TOC con Word automáticamente:", e)
        print("Abre el .docx y pulsa Sí al actualizar campos / F9 en el índice.")


if __name__ == "__main__":
    main()
