# -*- coding: utf-8 -*-
"""Unifica en la memoria el nombre de funcionalidad monitor↔admin: Reportes (no Solicitudes).

No toca: recuperación de cuenta, citas fisio, ni nombres técnicos de ruta/tabla
salvo aclaraciones entre paréntesis.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document

DOC = Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno.docx")
ESQUEMA = Path(r"C:\xampp\htdocs\proyecto-gym\docs\MEMORIA_ESQUEMA.md")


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


# Sustituciones exactas de párrafos conocidos (índice → texto nuevo)
# Se rellenan en runtime tras leer el doc si el índice sigue coincidiendo por contenido.

PARA_BY_CONTENT = [
    (
        "Monitor: mis clases, faltas, salas, materiales, solicitudes al admin.",
        "Monitor: mis clases, faltas, salas, materiales, reportes al admin.",
    ),
    (
        "Monitor: login → mis clases → marcar faltas → gestionar sala/material → abrir solicitud.",
        "Monitor: login → mis clases → marcar faltas → gestionar sala/material → abrir reporte.",
    ),
    (
        "Admin: login → panel → mantener catálogos → aprobar solicitudes → responder feedback / tickets.",
        "Admin: login → panel → mantener catálogos → aprobar reportes → responder feedback / tickets.",
    ),
    (
        "6.6.3 Acceso QR, faltas, solicitudes y soporte",
        "6.6.3 Acceso QR, faltas, reportes y soporte",
    ),
    (
        "Solicitudes al admin (p. ej. reportes): /monitor/formSolicitud y /monitor/verMisSolicitudes.",
        "Reportes al admin: /monitor/formSolicitud y /monitor/verMisSolicitudes (rutas históricas; UI «Reportes»).",
    ),
    (
        "Solicitudes de monitores: aprobar/rechazar en /admin/verSolicitudes.",
        "Reportes de monitores: aprobar/rechazar en /admin/verSolicitudes (UI «Reportes»).",
    ),
    (
        "CU11 — Crear y aprobar solicitud de monitor",
        "CU11 — Crear y aprobar reporte de monitor",
    ),
    (
        "Descripción: El monitor crea una solicitud; el admin la aprueba o rechaza.",
        "Descripción: El monitor crea un reporte; el admin lo aprueba o rechaza.",
    ),
    (
        "Admin revisa en verSolicitudes y aprueba/rechaza (A/R) con fecha de revisión.",
        "Admin revisa en verSolicitudes (Reportes) y aprueba/rechaza (A/R) con fecha de revisión.",
    ),
    (
        "Sin permisos; solicitud ya revisada.",
        "Sin permisos; reporte ya revisado.",
    ),
    (
        "Postcondición: Solicitud con estado final y trazabilidad.",
        "Postcondición: Reporte con estado final y trazabilidad.",
    ),
]


def patch_paragraph_fuzzy(text: str) -> str | None:
    """Reglas adicionales sobre un párrafo completo."""
    # Clase UML: mencionar alias UI
    if "Feedback, Solicitud, Material" in text:
        return text.replace(
            "Feedback, Solicitud, Material",
            "Feedback, Solicitud/Reporte, Material",
        )
    # Flujo CU11 principal si aún dice solicitud
    if text.startswith("El monitor abre") and "solicitud" in text.lower():
        return (
            text.replace("solicitud", "reporte")
            .replace("Solicitud", "Reporte")
        )
    if "formSolicitud" in text and "solicitud" in text.lower() and "CU11" not in text:
        # no tocar si ya lo hicimos
        pass
    return None


def main() -> None:
    doc = Document(str(DOC))
    changed = 0

    # Párrafos por coincidencia exacta
    mapping = {old: new for old, new in PARA_BY_CONTENT}
    for p in doc.paragraphs:
        t = p.text.strip()
        if t in mapping:
            set_text(p, mapping[t])
            changed += 1
            continue
        fuzzy = patch_paragraph_fuzzy(p.text)
        if fuzzy is not None and fuzzy != p.text:
            set_text(p, fuzzy)
            changed += 1

    # Flujo CU11: párrafos que empiezan por patrones
    for p in doc.paragraphs:
        t = p.text
        low = t.lower()
        # No tocar recuperación de cuenta ni citas fisio
        if "recuperacion" in low or "recuperación" in low:
            continue
        if "fisioterapeuta" in low or "citas de fisio" in low or "cita" in low and "fisio" in low:
            # Figura 6.8-13 habla de solicitudes de socios (citas) — dejar
            if "Figura 6.8-13" in t or "citas asignadas" in low:
                continue
        # CU11 flujo
        replacements = [
            ("crea una solicitud", "crea un reporte"),
            ("Crear solicitud", "Crear reporte"),
            ("nueva solicitud", "nuevo reporte"),
            ("la solicitud queda", "el reporte queda"),
            ("Solicitud pendiente", "Reporte pendiente"),
        ]
        newt = t
        for a, b in replacements:
            newt = newt.replace(a, b)
        if newt != t and ("monitor" in low or "CU11" in t or "verSolicitudes" in t or "formSolicitud" in t):
            set_text(p, newt)
            changed += 1

    # Tablas
    for ti, tbl in enumerate(doc.tables):
        for ri, row in enumerate(tbl.rows):
            for ci, cell in enumerate(row.cells):
                tx = cell.text.strip()
                low = tx.lower()

                # Permisos: celda Monitor = Solicitudes → Reportes
                if tx == "Solicitudes":
                    set_cell(cell, "Reportes")
                    changed += 1
                    continue

                if tx == "Crear y aprobar solicitud de monitor":
                    set_cell(cell, "Crear y aprobar reporte de monitor")
                    changed += 1
                    continue

                if tx == "Solicitud monitor→admin":
                    set_cell(cell, "Reporte monitor→admin")
                    changed += 1
                    continue

                # Diccionario: nombre de tabla técnica
                if tx == "solicitudes":
                    set_cell(cell, "solicitudes (UI: reportes)")
                    changed += 1
                    continue

                # RF ya está en Reportes — ok
                # Recuperación: NO tocar
                if "recuperación" in low or "recuperacion" in low:
                    continue

    doc.save(str(DOC))
    print("docx changes~", changed)

    # Esquema
    if ESQUEMA.exists():
        text = ESQUEMA.read_text(encoding="utf-8")
        new = text.replace(
            "| RF08 | Solicitudes de monitor (crear / aprobar) |",
            "| RF08 | Reportes de monitor (crear / aprobar) |",
        )
        # Nota en listado de tablas
        new = new.replace(
            "`solicitudes`, `comentarios`",
            "`solicitudes` (UI reportes), `comentarios`",
        )
        if new != text:
            ESQUEMA.write_text(new, encoding="utf-8")
            print("esquema updated")
        else:
            print("esquema unchanged")

    # Verificación
    d = Document(str(DOC))
    print("--- remaining solicitud* (revisar) ---")
    for i, p in enumerate(d.paragraphs):
        if "solicitud" in p.text.lower():
            print(i, p.text[:160])
    for ti, tbl in enumerate(d.tables):
        for ri, row in enumerate(tbl.rows):
            joined = " | ".join(c.text.strip() for c in row.cells)
            if "solicitud" in joined.lower():
                print(f"T{ti}r{ri}", joined[:160])


if __name__ == "__main__":
    main()
