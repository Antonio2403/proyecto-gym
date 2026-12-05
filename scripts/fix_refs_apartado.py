# -*- coding: utf-8 -*-
"""Convierte referencias §X / §X.Y al estilo del §4.5: «apartado X» / «apartados A a B»."""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document

DOC = Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno.docx")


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
    # Une todo en el primer párrafo (celdas suelen ser cortas)
    set_text(cell.paragraphs[0], text)
    for p in cell.paragraphs[1:]:
        set_text(p, "")


def rewrite_refs(text: str) -> str:
    if "§" not in text:
        return text

    # Rangos §6.3–§6.6 / §8-§13
    text = re.sub(
        r"§(\d+(?:\.\d+)?)[–\-−]§(\d+(?:\.\d+)?)",
        r"apartados \1 a \2",
        text,
    )

    # Con artículo / preposición
    text = re.sub(r"\b[Ee]n el §(\d+(?:\.\d+)?)", r"en el apartado \1", text)
    text = re.sub(r"\b[Dd]el §(\d+(?:\.\d+)?)", r"del apartado \1", text)
    text = re.sub(r"\b[Aa]l §(\d+(?:\.\d+)?)", r"al apartado \1", text)
    text = re.sub(r"\b[Ee]n §(\d+(?:\.\d+)?)", r"en el apartado \1", text)
    text = re.sub(r"\bel §(\d+(?:\.\d+)?)", r"el apartado \1", text)
    text = re.sub(r"\bEl §(\d+(?:\.\d+)?)", r"El apartado \1", text)
    text = re.sub(r"\blos §(\d+(?:\.\d+)?)", r"los apartados \1", text)

    # Resto de §N
    text = re.sub(r"§(\d+(?:\.\d+)?)", r"apartado \1", text)

    # Limpiezas menores
    text = text.replace("apartado apartado", "apartado")
    text = text.replace("apartados apartados", "apartados")
    text = text.replace("el el apartado", "el apartado")
    text = text.replace("del del apartado", "del apartado")
    text = text.replace("en el el apartado", "en el apartado")
    # "checklist apartado 5.6" → "checklist del apartado 5.6" si falta "del"
    text = re.sub(r"\bchecklist apartado\b", "checklist del apartado", text)
    text = re.sub(r"\bChecklist apartado\b", "Checklist del apartado", text)

    return text


def main() -> None:
    doc = Document(str(DOC))
    n = 0

    for p in doc.paragraphs:
        old = p.text
        if "§" not in old:
            continue
        new = rewrite_refs(old)
        if new != old:
            set_text(p, new)
            n += 1

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                old = cell.text
                if "§" not in old:
                    continue
                new = rewrite_refs(old)
                if new != old:
                    set_cell(cell, new)
                    n += 1

    doc.save(str(DOC))
    print("updated blocks", n)

    # verify leftovers
    d = Document(str(DOC))
    left_p = [(i, p.text[:120]) for i, p in enumerate(d.paragraphs) if "§" in p.text]
    left_t = []
    for ti, t in enumerate(d.tables):
        for ri, row in enumerate(t.rows):
            for ci, cell in enumerate(row.cells):
                if "§" in cell.text:
                    left_t.append((ti, ri, ci, cell.text[:80]))
    print("remaining § in paras", len(left_p))
    for x in left_p[:10]:
        print(" ", x)
    print("remaining § in tables", len(left_t))
    for x in left_t[:10]:
        print(" ", x)
    # sample 4.5 + a few converted
    print("sample 229:", d.paragraphs[229].text)
    print("sample 232:", d.paragraphs[232].text[:140])
    print("sample 187:", d.paragraphs[187].text)


if __name__ == "__main__":
    main()
