# -*- coding: utf-8 -*-
"""
Redistribuye espacio y puntos (viñetas) en proyecto_rocce_estructurado.docx:
- elimina párrafos vacíos sobrantes
- unifica espaciado de títulos y cuerpo
- convierte secuencias de puntos en viñetas con sangría
- márgenes algo más aprovechados
- actualiza TOC y exporta ODT
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Twips

DOCX = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.docx")
ODT = Path(r"C:\Users\anton\Downloads\proyecto_rocce_estructurado.odt")
PURPLE = RGBColor(0x65, 0x09, 0x53)
FONT = "Times New Roman"

BULLET_PREFIX_RE = re.compile(r"^([•·▪◦\-–—*]|\d+[\.\)])\s+")
INTRO_COLON_RE = re.compile(r"[:：]\s*$")
SUBHEAD_RE = re.compile(
    r"^(Riesgos identificados|Medidas preventivas|Los roles principales|"
    r"Arsys|Hostalia|Nota:|También|La |El |Se |En |Para |Con |Tipo de|"
    r"Stack |Estructura |Entidades |Roles |Funciones |Requisitos |"
    r"Configuración |Los correos |Hay que |Plantillas |Guía |"
    r"Emails |Se utiliza |Parque Nacional|Relaciones |Tablas )\b",
    re.I,
)


def is_heading(p) -> bool:
    pPr = p._element.find(qn("w:pPr"))
    if pPr is not None and pPr.find(qn("w:outlineLvl")) is not None:
        return True
    st = (p.style.name if p.style else "") or ""
    return st.startswith(("Heading", "Título", "Titulo"))


def outline_level(p) -> int | None:
    pPr = p._element.find(qn("w:pPr"))
    if pPr is None:
        return None
    ol = pPr.find(qn("w:outlineLvl"))
    if ol is None:
        return None
    try:
        return int(ol.get(qn("w:val")))
    except Exception:
        return 0


def is_toc_para(p) -> bool:
    st = (p.style.name if p.style else "") or ""
    if st.lower().startswith("toc"):
        return True
    t = p.text or ""
    return bool(re.search(r"\t\d+\s*$", t))


def ensure_spacing(p, *, before=None, after=None, line=1.15, left=None, hang=None):
    pf = p.paragraph_format
    if before is not None:
        pf.space_before = Pt(before)
    if after is not None:
        pf.space_after = Pt(after)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = line
    if left is not None:
        pf.left_indent = Cm(left)
    if hang is not None:
        pf.first_line_indent = Cm(-hang)


def strip_list_marker(text: str) -> str:
    return BULLET_PREFIX_RE.sub("", text).strip()


def looks_like_bullet_item(text: str) -> bool:
    t = strip_list_marker(text.strip())
    if not t or len(t) > 320:
        return False
    if is_listish(t):
        return True
    # ítems cortos tipo catálogo / obligación
    if len(t) <= 160 and not t.endswith("."):
        return False
    return False


def should_start_bullet_run(prev: str, cur: str) -> bool:
    cur_c = strip_list_marker(cur.strip())
    if not cur_c:
        return False
    if is_listish(cur_c):
        return True
    if prev and INTRO_COLON_RE.search(strip_list_marker(prev.strip())):
        # tras intro con ":" los siguientes suelen ser puntos
        if not SUBHEAD_RE.match(cur_c) or len(cur_c) < 180:
            return True
    return False


def continue_bullet_run(text: str) -> bool:
    t = text.strip()
    if not t:
        return False
    if is_listish(t):
        return True
    if SUBHEAD_RE.match(t) and len(t) > 90 and not LABEL_ITEM_RE.match(strip_list_marker(t)):
        return False
    # prosa nueva (párrafo largo explicativo), salvo etiqueta Tipo:
    if len(t) > 260 and not LABEL_ITEM_RE.match(strip_list_marker(t)):
        return False
    # subtítulo corto sin aspecto de ítem
    if len(t) < 40 and not t.endswith(".") and ":" not in t and not BULLET_PREFIX_RE.match(t):
        if not re.match(r"^\d+[\.\)]\s+", t):
            return False
    return True


def apply_bullet_format(p, text: str):
    clean = strip_list_marker(text)
    # reescribir con viñeta tipográfica
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    run = p.add_run(f"• {clean}")
    run.font.name = FONT
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0, 0, 0)
    ensure_spacing(p, before=0, after=3, line=1.15, left=0.7, hang=0.35)
    # estilo List si existe
    try:
        p.style = "List"
    except Exception:
        pass


def apply_body_format(p):
    # deshacer viñeta falsa de una pasada anterior
    raw = p.text.strip()
    if raw.startswith("•"):
        clean = strip_list_marker(raw)
        for r in list(p.runs):
            r._element.getparent().remove(r._element)
        run = p.add_run(clean)
        run.font.name = FONT
        run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0, 0, 0)
        try:
            p.style = "Standard"
        except Exception:
            pass
    ensure_spacing(p, before=0, after=8, line=1.15, left=0, hang=0)
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.first_line_indent = Cm(0)
    for r in p.runs:
        if r.font.size is None:
            r.font.size = Pt(12)
        if not r.font.name:
            r.font.name = FONT


def apply_heading_format(p):
    lvl = outline_level(p)
    if lvl == 0 or lvl is None:
        ensure_spacing(p, before=16, after=6, line=1.15)
        size = 16
    else:
        ensure_spacing(p, before=12, after=4, line=1.15)
        size = 13
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.first_line_indent = Cm(0)
    # mantener/forzar morado en runs
    if not p.runs:
        run = p.add_run(p.text)
    for r in p.runs:
        r.font.name = FONT
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
        r.font.size = Pt(size)
        r.bold = True
        r.font.color.rgb = PURPLE


def remove_empty_paragraphs(doc: Document) -> int:
    removed = 0
    body = doc.element.body
    # no borrar el último párrafo vacío obligatorio de Word si fuera el único
    paras = list(doc.paragraphs)
    for p in paras:
        if p.text.strip():
            continue
        if is_heading(p) or is_toc_para(p):
            continue
        # conservar saltos de página explícitos
        pPr = p._element.find(qn("w:pPr"))
        if pPr is not None and pPr.find(qn("w:sectPr")) is not None:
            continue
        if pPr is not None:
            for child in pPr:
                if child.tag == qn("w:pageBreakBefore"):
                    continue
        # si el párrafo solo tiene un break de página en el run, conservar
        has_break = any(r._element.find(qn("w:br")) is not None for r in p.runs)
        if has_break:
            continue
        parent = p._element.getparent()
        if parent is None:
            continue
        # no dejar el body sin ningún párrafo
        if parent.tag == qn("w:body") and len(list(parent.findall(qn("w:p")))) <= 1:
            continue
        parent.remove(p._element)
        removed += 1
    return removed


def is_short_subhead(text: str) -> bool:
    t = text.strip()
    return 0 < len(t) <= 55 and not BULLET_PREFIX_RE.match(t) and (
        not t.endswith(".") or t.count(" ") <= 4
    )


# Etiqueta corta tipo "Clientes:", "RF01 —", no frases largas con ":"
LABEL_ITEM_RE = re.compile(
    r"^(?!.{41}:)([A-ZÁÉÍÓÚÜÑ][\wÁÉÍÓÚÜÑáéíóúüñ\-]{1,28}"
    r"(?:\s+[A-ZÁÉÍÓÚÜÑa-záéíóúüñ\-]{1,20}){0,2}):\s+\S",
)
LISTISH_START_RE = re.compile(
    r"^(Elaborar|Realizar|Adoptar|Informar|Consultar|Proporcionar|Designar|Vigilar|"
    r"Investigar|Copias|Pruebas|Exportación|Respaldo|Control|Revisión|Checklist|"
    r"Backend|Frontend|Persistencia|Correo|Pagos|Despliegue|index\.php|controller/|"
    r"model/|views/|db/|js/|stripe|Admin|Trabajador|Investigador|Usuario|"
    r"Autenticación|CRUD|Temporada|Entradas|Comentarios|Asistencias|Avisos|"
    r"Emergencias|Proyectos|Mapa|RF\d+)\b"
)


def is_listish(text: str) -> bool:
    # Importante: ignorar una "•" previa; si no, las viñetas falsas se perpetúan
    t = strip_list_marker(text.strip())
    if not t:
        return False
    if re.match(r"^RF\d+", t) or t.startswith("$"):
        return True
    if LABEL_ITEM_RE.match(t):
        return True
    if LISTISH_START_RE.match(t):
        return True
    return False


def is_compact_item(text: str) -> bool:
    """Ítem de lista compacto (obligaciones, medidas, costes…)."""
    t = text.strip()
    if not t or len(t) > 320:
        return False
    if is_listish(t):
        return True
    if is_short_subhead(t) and len(t) < 45 and not t.endswith("."):
        return False
    # frases cortas de lista genérica
    if len(t) <= 140 and not re.match(r"^(El |La |Los |Las |Se |En |Para |Hay |Con )\b", t):
        return True
    return False


def mark_bullets_in_section(paras: list) -> list[bool]:
    """Devuelve máscara: qué párrafos de contenido (no heading) son viñetas."""
    flags = [False] * len(paras)
    n = len(paras)

    # 1) Pasada por intros con ":" / marcadores explícitos
    i = 0
    while i < n:
        t = paras[i].text.strip()
        prev = paras[i - 1].text.strip() if i > 0 else ""
        if should_start_bullet_run(prev, t) or looks_like_bullet_item(t):
            j = i
            while j < n:
                tj = paras[j].text.strip()
                if not tj:
                    j += 1
                    continue
                if j > i and not continue_bullet_run(tj) and not looks_like_bullet_item(tj):
                    break
                prev_j = prev if j == i else paras[j - 1].text.strip()
                if not should_start_bullet_run(prev_j, tj) and not looks_like_bullet_item(tj):
                    if j == i:
                        pass
                    elif (prev and INTRO_COLON_RE.search(strip_list_marker(prev))) or (
                        j > i and flags[j - 1]
                    ):
                        tj_c = strip_list_marker(tj)
                        if (
                            len(tj_c) <= 320
                            and not (SUBHEAD_RE.match(tj_c) and len(tj_c) > 100 and not is_listish(tj_c))
                        ):
                            flags[j] = True
                            j += 1
                            continue
                        break
                    else:
                        break
                flags[j] = True
                j += 1
            idxs = [k for k in range(i, j) if paras[k].text.strip() and flags[k]]
            if len(idxs) == 1:
                only = strip_list_marker(paras[idxs[0]].text)
                if not is_listish(only):
                    if not (prev and INTRO_COLON_RE.search(strip_list_marker(prev))):
                        flags[idxs[0]] = False
            # cierre prosa al final de una lista ("Se utiliza…", "Estas obligaciones…")
            if len(idxs) >= 2:
                last = strip_list_marker(paras[idxs[-1]].text)
                if re.match(r"^(Se utiliza|Estas obligaciones|También se|Nota)\b", last):
                    flags[idxs[-1]] = False
            i = max(j, i + 1)
        else:
            i += 1

    # 2) Tras subtítulo corto ("Medidas preventivas", "Riesgos…"): ítems compactos
    for i, p in enumerate(paras):
        t = p.text.strip()
        if not is_short_subhead(t):
            continue
        j = i + 1
        run = []
        while j < n:
            tj = paras[j].text.strip()
            if not tj:
                j += 1
                continue
            if is_short_subhead(tj) and not BULLET_PREFIX_RE.match(tj):
                break
            if not is_compact_item(tj):
                break
            run.append(j)
            j += 1
        if len(run) >= 2:
            for k in run:
                flags[k] = True

    # 3) Rachas de ≥3 párrafos compactos con aspecto de lista (p. ej. obligaciones PRL)
    i = 0
    while i < n:
        if flags[i] or not paras[i].text.strip():
            i += 1
            continue
        run = []
        j = i
        while j < n:
            tj = paras[j].text.strip()
            if not tj:
                j += 1
                continue
            if flags[j]:
                break
            if is_short_subhead(tj) and len(tj) < 45 and not tj.endswith("."):
                break
            if not is_compact_item(tj):
                break
            if not run and len(strip_list_marker(tj)) > 160 and not is_listish(tj):
                break
            run.append(j)
            j += 1
        if len(run) >= 3:
            listish_n = sum(1 for k in run if is_listish(paras[k].text))
            if listish_n >= max(2, (len(run) + 1) // 2):
                for k in run:
                    flags[k] = True
            i = run[-1] + 1
        else:
            i += 1

    # 4) Limpieza final de falsos positivos
    for i, p in enumerate(paras):
        if not flags[i]:
            continue
        t = strip_list_marker(p.text.strip())
        if re.match(r"^[\wÁÉÍÓÚÜÑáéíóúüñ. ]+:\s*$", t):
            flags[i] = False
            continue
        if re.match(
            r"^(Se utiliza|Estas obligaciones|También se|Nota|Tipo de organización|"
            r"Todos ellos|El front-controller|Los correos|Hay que|Plantillas)\b",
            t,
        ):
            flags[i] = False
            continue
        # puente narrativo dentro de una lista
        if t.endswith("por ejemplo:") or t.endswith("incluyendo:"):
            flags[i] = False

    # 5) Una sola viñeta aislada (sin vecinos) suele ser prosa mal marcada
    for i, p in enumerate(paras):
        if not flags[i]:
            continue
        prev_b = i > 0 and flags[i - 1]
        next_b = i + 1 < n and flags[i + 1]
        if not prev_b and not next_b:
            t = strip_list_marker(p.text.strip())
            if not (t.startswith("$") or re.match(r"^RF\d+", t)):
                flags[i] = False

    return flags


def redistribute_section_points(doc: Document) -> tuple[int, int]:
    """Aplica formato de viñeta a secuencias de puntos por apartado."""
    # agrupar por secciones entre headings
    groups: list[list] = []
    current: list = []
    for p in doc.paragraphs:
        if is_toc_para(p):
            continue
        if is_heading(p):
            if current:
                groups.append(current)
            current = []
            continue
        current.append(p)
    if current:
        groups.append(current)

    bullet_count = 0
    body_count = 0
    for group in groups:
        # filtrar vacíos ya deberían estar casi fuera
        content = [p for p in group if p.text.strip()]
        if not content:
            continue
        flags = mark_bullets_in_section(content)
        for p, is_b in zip(content, flags):
            if is_b:
                apply_bullet_format(p, p.text)
                bullet_count += 1
            else:
                apply_body_format(p)
                body_count += 1
    return bullet_count, body_count


def format_all_headings(doc: Document) -> int:
    n = 0
    for p in doc.paragraphs:
        if is_toc_para(p):
            continue
        if is_heading(p):
            apply_heading_format(p)
            n += 1
    return n


def tune_margins(doc: Document):
    for s in doc.sections:
        s.top_margin = Cm(2.0)
        s.bottom_margin = Cm(2.0)
        s.left_margin = Cm(2.2)
        s.right_margin = Cm(2.0)


def tighten_title_block(doc: Document):
    """Portada/título: menos aire entre líneas iniciales."""
    seen = 0
    for p in doc.paragraphs:
        t = p.text.strip()
        if is_heading(p) or t.startswith("1."):
            break
        if is_toc_para(p) or t.lower().startswith("índice") or "TOC" in t:
            ensure_spacing(p, before=6, after=6, line=1.15)
            continue
        if t:
            before = 0 if seen else 24
            after = 4 if seen < 3 else 8
            ensure_spacing(p, before=before, after=after, line=1.15)
            seen += 1


def refresh_word_and_odt():
    ps = f"""
$ErrorActionPreference='Stop'
$word=New-Object -ComObject Word.Application
$word.Visible=$false; $word.DisplayAlerts=0
$d=$word.Documents.Open('{DOCX}')
$d.Repaginate()
foreach($toc in $d.TablesOfContents){{$toc.Update()}}
$null=$d.Fields.Update()
$d.Save()
try{{$d.SaveAs([ref]'{ODT}',[ref]15); 'ODT_OK'}}catch{{$_.Exception.Message}}
$d.Close(); $word.Quit()
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    return (r.stdout or "").strip(), (r.stderr or "").strip()


def main():
    doc = Document(str(DOCX))
    tune_margins(doc)
    removed = remove_empty_paragraphs(doc)
    # segunda pasada por si quedan dobles
    removed += remove_empty_paragraphs(doc)
    heads = format_all_headings(doc)
    bullets, bodies = redistribute_section_points(doc)
    tighten_title_block(doc)
    doc.save(str(DOCX))
    out, err = refresh_word_and_odt()
    print(f"empty_removed={removed}")
    print(f"headings_formatted={heads}")
    print(f"bullets_formatted={bullets}")
    print(f"body_formatted={bodies}")
    print(out or err)


if __name__ == "__main__":
    main()
