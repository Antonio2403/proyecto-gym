# -*- coding: utf-8 -*-
"""Marca toda la memoria como español (es-ES) para el corrector ortográfico de Word."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

DOC = Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno.docx")
LANG = "es-ES"


def set_lang_on_rPr(rPr, lang: str = LANG) -> None:
    el = rPr.find(qn("w:lang"))
    if el is None:
        el = OxmlElement("w:lang")
        rPr.append(el)
    el.set(qn("w:val"), lang)
    el.set(qn("w:eastAsia"), lang)
    # bidi: dejar un valor razonable; no afecta al español
    if el.get(qn("w:bidi")) is None:
        el.set(qn("w:bidi"), "ar-SA")


def ensure_rPr(parent):
    rPr = parent.find(qn("w:rPr"))
    if rPr is None:
        rPr = OxmlElement("w:rPr")
        # En estilos/párrafos, rPr suele ir al inicio de pPr/rPrDefault
        parent.insert(0, rPr)
    return rPr


def main() -> None:
    doc = Document(str(DOC))
    n_runs = 0
    n_styles = 0

    # 1) Idioma por defecto del documento
    styles_el = doc.styles.element
    dd = styles_el.find(qn("w:docDefaults"))
    if dd is None:
        dd = OxmlElement("w:docDefaults")
        styles_el.insert(0, dd)
    rPrDefault = dd.find(qn("w:rPrDefault"))
    if rPrDefault is None:
        rPrDefault = OxmlElement("w:rPrDefault")
        dd.append(rPrDefault)
    rPr = rPrDefault.find(qn("w:rPr"))
    if rPr is None:
        rPr = OxmlElement("w:rPr")
        rPrDefault.append(rPr)
    set_lang_on_rPr(rPr)

    # 2) themeFontLang en settings
    settings = doc.settings.element
    tf = settings.find(qn("w:themeFontLang"))
    if tf is None:
        tf = OxmlElement("w:themeFontLang")
        settings.append(tf)
    tf.set(qn("w:val"), LANG)
    tf.set(qn("w:eastAsia"), LANG)

    # Forzar relectura ortográfica al abrir
    ps = settings.find(qn("w:proofState"))
    if ps is None:
        ps = OxmlElement("w:proofState")
        settings.append(ps)
    ps.set(qn("w:spelling"), "dirty")
    ps.set(qn("w:grammar"), "dirty")

    # 3) Estilos
    for style in doc.styles:
        try:
            el = style.element
        except Exception:
            continue
        rPr = el.find(qn("w:rPr"))
        if rPr is None:
            # Solo forzar en estilos de párrafo/carácter usados; crear rPr mínimo
            rPr = OxmlElement("w:rPr")
            el.append(rPr)
        set_lang_on_rPr(rPr)
        n_styles += 1

    # 4) Todos los runs del body (párrafos + tablas)
    for p in doc.paragraphs:
        for run in p.runs:
            rPr = run._element.get_or_add_rPr()
            set_lang_on_rPr(rPr)
            n_runs += 1
        # idioma a nivel de párrafo (pPr/rPr)
        pPr = p._element.get_or_add_pPr()
        rPr = pPr.find(qn("w:rPr"))
        if rPr is None:
            rPr = OxmlElement("w:rPr")
            pPr.append(rPr)
        set_lang_on_rPr(rPr)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for run in p.runs:
                        rPr = run._element.get_or_add_rPr()
                        set_lang_on_rPr(rPr)
                        n_runs += 1
                    pPr = p._element.get_or_add_pPr()
                    rPr = pPr.find(qn("w:rPr"))
                    if rPr is None:
                        rPr = OxmlElement("w:rPr")
                        pPr.append(rPr)
                    set_lang_on_rPr(rPr)

    # Headers / footers
    for section in doc.sections:
        for part in (section.header, section.footer):
            for p in part.paragraphs:
                for run in p.runs:
                    rPr = run._element.get_or_add_rPr()
                    set_lang_on_rPr(rPr)
                    n_runs += 1

    doc.save(str(DOC))
    print("saved", DOC.name, "styles", n_styles, "runs", n_runs, "lang", LANG)

    # verify
    d2 = Document(str(DOC))
    dd = d2.styles.element.find(qn("w:docDefaults"))
    lang = dd.find(qn("w:rPrDefault")).find(qn("w:rPr")).find(qn("w:lang"))
    print("docDefault now", dict(lang.attrib))


if __name__ == "__main__":
    main()
