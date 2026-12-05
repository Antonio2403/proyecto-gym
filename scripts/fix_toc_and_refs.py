# -*- coding: utf-8 -*-
"""
Ajusta referencias tras retocar la memoria (sin anexos, bibliografía = 14)
y regenera el índice con números de página actualizados vía Word.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"


def set_text(paragraph, text: str) -> None:
    if paragraph.runs:
        paragraph.runs[0].text = text
        for r in paragraph.runs[1:]:
            r.text = ""
    else:
        paragraph.add_run(text)


def set_cell(cell, text: str) -> None:
    if not cell.paragraphs:
        cell.text = text
        return
    set_text(cell.paragraphs[0], text)
    for p in cell.paragraphs[1:]:
        set_text(p, "")


def rewrite(text: str) -> str:
    if not text:
        return text
    old = text

    # Bibliografía renumerada
    text = text.replace("15. Bibliografía", "14. Bibliografía")
    text = re.sub(r"\bapartado 15\b", "apartado 14", text, flags=re.I)
    text = re.sub(r"\bpunto 15\b", "apartado 14", text, flags=re.I)

    # Anexos → apartados del cuerpo
    repls = [
        (r"\bAnexo A\b", "apartado 6.1"),
        (r"\bAnexo B\b", "apartado 6"),
        (r"\bel Anexo A\b", "el apartado 6.1"),
        (r"\bel Anexo B\b", "el apartado 6"),
        (r"\bel Anexo C\b", "el apartado 6.8"),
        (r"\bAnexo C\b", "apartado 6.8"),
        (r"\bel Anexo D\b", "el apartado 8.2"),
        (r"\bAnexo D\b", "apartado 8.2"),
        (r"\bel Anexo E\b", "el apartado 8.6"),
        (r"\bAnexo E\b", "apartado 8.6"),
        (r"\bel Anexo F\b", "el apartado 4.2"),
        (r"\bAnexo F\b", "apartado 4.2"),
        (r"\bel Anexo G\b", "el apartado 4.5"),
        (r"\bAnexo G\b", "apartado 4.5"),
        (r"\bel Anexo H\b", "el apartado 8.7"),
        (r"\bAnexo H\b", "apartado 8.7"),
        (r"\blos Anexos\b", "los apartados de diseño y pruebas"),
        (r"\bAnexos\b", "apartados de apoyo"),
    ]
    for pat, rep in repls:
        text = re.sub(pat, rep, text)

    # Frases típicas
    text = text.replace(
        "ampliar en apartado 4.5 / apartado 4.5",
        "ampliar en el apartado 4.5",
    )
    text = text.replace("Anexo G / apartado 4.5", "apartado 4.5")
    text = text.replace("apartado 4.5 / apartado 4.5", "apartado 4.5")
    text = re.sub(r"ampliar en el apartado 4\.5 / apartado 4\.5", "ampliar en el apartado 4.5", text)
    text = re.sub(
        r"ampliar en Anexo G / apartado 4\.5",
        "ampliar en el apartado 4.5",
        text,
    )

    # 10.4 eliminado
    text = text.replace("— hoy no aplica (apartado 10.4).", "— hoy no aplica.")
    text = text.replace("(apartado 10.4)", "")
    text = text.replace("apartado 10.4", "documentación de usuario (apartado 10)")

    # 12.7 eliminado
    text = text.replace("apartado 12.7", "apartado 12")
    text = text.replace("(apartado 12.7)", "")

    # § residual → apartado
    if "§" in text:
        text = re.sub(
            r"§(\d+(?:\.\d+)?)[–\-−]§(\d+(?:\.\d+)?)",
            r"apartados \1 a \2",
            text,
        )
        text = re.sub(r"§(\d+(?:\.\d+)?)", r"apartado \1", text)

    # limpiezas
    text = re.sub(r"\bel el apartado\b", "el apartado", text)
    text = re.sub(r"\bapartado apartado\b", "apartado", text)
    text = re.sub(r"\bapartado (\d+(?:\.\d+)?) y apartado \1\b", r"apartado \1", text)
    text = re.sub(r"\bApartado (\d+(?:\.\d+)?) y apartado \1\b", r"Apartado \1", text)
    text = re.sub(r"\bapartado (\d+(?:\.\d+)?) / apartado \1\b", r"apartado \1", text)
    text = re.sub(r"  +", " ", text)

    return text if text != old else old


def fix_docx_refs(doc: Document) -> int:
    n = 0
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        # no tocar entradas del TOC (toc 1 / toc 2)
        if st.startswith("toc"):
            continue
        old = p.text
        if not old.strip():
            continue
        new = rewrite(old)
        if new != old:
            set_text(p, new)
            n += 1
            print("P:", old[:70], "->", new[:70])

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                old = cell.text
                if not old.strip():
                    continue
                new = rewrite(old)
                if new != old:
                    set_cell(cell, new)
                    n += 1
                    print("C:", old[:70], "->", new[:70])
    return n


def update_toc_with_word(path: Path) -> None:
    import win32com.client  # may fail; caller can use PowerShell fallback

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    try:
        d = word.Documents.Open(str(path.resolve()))
        for toc in d.TablesOfContents:
            toc.Update()
        d.Fields.Update()
        d.Save()
        d.Close()
    finally:
        word.Quit()


def main():
    doc = Document(str(DOC))
    n = fix_docx_refs(doc)
    try:
        doc.save(str(DOC))
        print("Saved refs", n)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED refs ->", DOC_CU, n)
        return

    # TOC via PowerShell COM (más fiable en este entorno)
    print("refs_ok", n)


if __name__ == "__main__":
    main()
