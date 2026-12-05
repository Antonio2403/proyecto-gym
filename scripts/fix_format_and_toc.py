# -*- coding: utf-8 -*-
"""
Restaura estilos/formato perdidos tras redistribuir espacio
y actualiza índice + páginas con Word.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

ROOT = Path(r"C:\xampp\htdocs\proyecto-gym")
DOC = ROOT / "docs" / "Memoria_Spartum_relleno.docx"
DOC_CU = ROOT / "docs" / "Memoria_Spartum_cu.docx"
FONT = "Times New Roman"
GRAY = RGBColor(0x66, 0x66, 0x66)

H2_TITLES = {
    "3.6. Reglas de negocio",
    "6.5. Modelo entidad-relación",
}
H3_TITLES = {
    "6.1.1 Catálogo de casos de uso",
    "6.1.2 Casos de uso críticos (detalle)",
    "6.6.1 Usuarios y roles",
    "6.6.2 Planes, instalaciones, actividades y reservas",
    "6.6.3 Acceso QR, faltas, reportes y soporte",
}


def set_run_font(run, *, size=12, bold=None, italic=None, color=None):
    run.font.name = FONT
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def ensure_runs(paragraph):
    """Si el texto está en w:t sin runs python-docx útiles, no tocar TOC."""
    return paragraph


def format_paragraph_text(paragraph, *, size=12, bold=None, italic=None, color=None):
    t = paragraph.text
    if not t.strip():
        return
    if not paragraph.runs:
        paragraph.add_run(t)
        # clear duplicate? text already in XML might double — avoid if no runs was false positive
    # Reescribir en un solo run formateado
    text = paragraph.text
    for r in paragraph.runs:
        r.text = ""
    if paragraph.runs:
        paragraph.runs[0].text = text
        set_run_font(paragraph.runs[0], size=size, bold=bold, italic=italic, color=color)
    else:
        run = paragraph.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic, color=color)


def move_paragraph_before(paragraph, before_paragraph):
    el = paragraph._element
    el.getparent().remove(el)
    before_paragraph._element.addprevious(el)


def restore_styles(doc: Document) -> list[str]:
    done = []
    p612 = None
    anchor_612 = None

    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        if st.startswith("toc"):
            continue
        t = p.text.strip()

        if t in H2_TITLES and st != "Heading 2":
            p.style = "Heading 2"
            format_paragraph_text(p, size=14, bold=True)
            done.append(f"H2:{t}")
        elif t in H3_TITLES and st != "Heading 3":
            try:
                p.style = "Heading 3"
            except Exception:
                # crear estilo básico si faltara
                p.style = "Heading 2"
            format_paragraph_text(p, size=12, bold=True)
            done.append(f"H3:{t}")

        if t == "6.1.2 Casos de uso críticos (detalle)":
            p612 = p
        # ancla: primer bloque detallado tras el catálogo
        if (
            anchor_612 is None
            and p612 is None
            and t.startswith("Actor/es:")
        ):
            # too early potentially; set later with better heuristic
            pass

    # Reubicar 6.1.2 justo antes del primer CU críticoo (CU03/CU04/CU01 headers)
    # Buscar de nuevo tras estilos
    p612 = None
    first_cu_detail = None
    seen_611 = False
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        if st.startswith("toc"):
            continue
        t = p.text.strip()
        if t.startswith("6.1.1"):
            seen_611 = True
            continue
        if t == "6.1.2 Casos de uso críticos (detalle)":
            p612 = p
            continue
        if seen_611 and first_cu_detail is None:
            if re.match(r"^CU0[1-4]\s*—", t) or t.startswith("Actor/es:"):
                first_cu_detail = p

    if p612 is not None and first_cu_detail is not None:
        # solo mover si 6.1.2 está después del detalle
        idxs = {id(p._element): i for i, p in enumerate(doc.paragraphs)}
        if idxs[id(p612._element)] > idxs[id(first_cu_detail._element)]:
            move_paragraph_before(p612, first_cu_detail)
            done.append("moved:6.1.2 before CU detail")

    return done


def normalize_body_and_captions(doc: Document) -> int:
    n = 0
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        if st.startswith("toc"):
            continue
        t = p.text.strip()
        if not t:
            continue

        if st.startswith("Heading"):
            # forzar TNR
            size = 16 if st == "Heading 1" else 14 if st == "Heading 2" else 12
            format_paragraph_text(p, size=size, bold=True)
            n += 1
            continue

        if t.startswith("Figura ") or t.startswith("Fig. "):
            format_paragraph_text(p, size=10, italic=True, color=GRAY)
            n += 1
            continue

        # Títulos de CU en negrita
        if re.match(r"^CU\d+\s*—", t) and st == "Normal":
            format_paragraph_text(p, size=12, bold=True)
            n += 1
            continue

        # Cuerpo Normal / List Bullet → TNR 12
        if st in ("Normal", "List Bullet"):
            # no machacar si ya está bien
            needs = False
            for r in p.runs:
                if not (r.text or "").strip():
                    continue
                if r.font.name not in (None, FONT):
                    needs = True
                if r.font.size is None:
                    needs = True
            if needs or not p.runs:
                italic = any(bool(r.italic) for r in p.runs) if p.runs else False
                bold = any(bool(r.bold) for r in p.runs) if p.runs else False
                format_paragraph_text(p, size=12, bold=bold or None, italic=italic or None)
                n += 1
    return n


def format_tables(doc: Document) -> int:
    n = 0
    for table in doc.tables:
        for ri, row in enumerate(table.rows):
            for cell in row.cells:
                for p in cell.paragraphs:
                    if not p.text.strip():
                        continue
                    text = p.text
                    for r in p.runs:
                        r.text = ""
                    if p.runs:
                        p.runs[0].text = text
                        set_run_font(p.runs[0], size=9, bold=(ri == 0))
                    else:
                        run = p.add_run(text)
                        set_run_font(run, size=9, bold=(ri == 0))
                    n += 1
    return n


def update_toc_word(path: Path) -> None:
    ps = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open('{(path.resolve())}')
$doc.Repaginate()
foreach ($toc in $doc.TablesOfContents) {{ $toc.Update() }}
$null = $doc.Fields.Update()
$doc.Repaginate()
foreach ($toc in $doc.TablesOfContents) {{ $toc.Update() }}
$doc.Save()
$doc.Close()
$word.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
Write-Output 'TOC_OK'
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(r.stderr or r.stdout)
    print(r.stdout.strip())


def verify(path: Path) -> None:
    doc = Document(str(path))
    heads = [
        p.text.strip()
        for p in doc.paragraphs
        if p.style and p.style.name in ("Heading 1", "Heading 2", "Heading 3") and p.text.strip()
    ]
    # TOC usually only levels 1-2
    toc = []
    for p in doc.paragraphs:
        if p.style and str(p.style.name).startswith("toc") and p.text.strip():
            t = p.text.strip()
            title = t.rsplit("\t", 1)[0].strip() if "\t" in t else t
            page = t.rsplit("\t", 1)[1].strip() if "\t" in t else "?"
            toc.append((title, page))
    h12 = [
        p.text.strip()
        for p in doc.paragraphs
        if p.style and p.style.name in ("Heading 1", "Heading 2") and p.text.strip()
    ]
    print(f"H1+H2={len(h12)} H1+H2+H3={len(heads)} TOC={len(toc)}")
    orphans = [t for t, _ in toc if t not in h12]
    missing = [h for h in h12 if h not in {t for t, _ in toc}]
    if orphans:
        print("TOC orphan:", orphans)
    if missing:
        print("Missing in TOC:", missing)
    print("TOC head:", toc[:3])
    print("TOC tail:", toc[-5:])
    for title in sorted(H2_TITLES | H3_TITLES):
        found = next((p.style.name for p in doc.paragraphs if p.text.strip() == title), None)
        print("style", title, "->", found)
    if not orphans and not missing and len(h12) == len(toc):
        print("PRINT-READY")
    else:
        print("CHECK-NEEDED")


def main():
    doc = Document(str(DOC))
    restored = restore_styles(doc)
    print("restored", restored)
    n_body = normalize_body_and_captions(doc)
    print("formatted paras", n_body)
    n_tbl = format_tables(doc)
    print("formatted table cells", n_tbl)
    try:
        doc.save(str(DOC))
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED ->", DOC_CU)
        return
    update_toc_word(DOC)
    shutil.copy2(DOC, DOC_CU)
    verify(DOC)


if __name__ == "__main__":
    main()
