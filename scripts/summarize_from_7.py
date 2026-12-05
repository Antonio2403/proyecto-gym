# -*- coding: utf-8 -*-
"""
Resume el texto desde §7 (mantiene tablas, imágenes y pies Figura.*).
Regenera el campo TOC del índice.
"""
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

# Textos cortos por encabezado exacto (H1/H2). None = no tocar (solo imgs/tablas).
SUMMARIES: dict[str, list[str]] = {
    "7. Implementación": [
        "En este apartado resumo cómo he construido Spartum: stack, estructura MVC, seguridad, "
        "AJAX, correos, Stripe, responsive y configuración de despliegue, con evidencias en HelioHost.",
    ],
    "7.1. Stack y justificación tecnológica": [
        "Elegí un stack alineado con el ciclo DAW y con el tipo de app: PHP (MVC, sesiones y roles), "
        "MySQL (PDO), JavaScript/AJAX en cliente, HTML/CSS con Tailwind, PHPMailer (SMTP), Stripe "
        "(pagos demo), Bramus Router y Composer. Es conocido, suficiente y desplegable en hosting compartido.",
    ],
    "7.2. Estructura de carpetas del proyecto": [
        "El repo separa responsabilidades: public/ (front controller e índice), app/ (controladores, "
        "modelos y vistas por rol), core/ (router, helpers, mail, seguridad), routers/, sql/ o migraciones, "
        "docs/ (memoria y capturas) y scripts/ de apoyo. Composer gestiona vendor/; .env queda fuera de Git.",
    ],
    "7.3. Capas: modelos, controladores y vistas": [
        "Sigo un MVC propio: los controladores reciben la petición y aplican permisos; los modelos "
        "acceden a MySQL con PDO; las vistas PHP/Tailwind renderizan por perfil (público, socio, admin, "
        "monitor, fisio). Helpers centrales cubren auth, CSRF, mail y utilidades compartidas.",
    ],
    "7.4. Seguridad (CSRF, sesiones, hashes, validaciones FE/BE)": [
        "Protejo mutaciones con CSRF; sesiones con cookies HttpOnly/SameSite, regeneración al login y "
        "timeout; contraseñas con hash (password_verify) y política fuerte; autorización por roles; "
        "validación FE+BE; .htaccess bloquea app/core/vendor/.env; secretos solo en .env; cabeceras HTTP básicas.",
    ],
    "7.5. AJAX (≥2 procesos)": [
        "Hay varios flujos AJAX (listados admin, filtros, horas de fisio, etc.) que actualizan la UI "
        "sin recargar. Destaco al menos dos: consultas dinámicas del panel admin y disponibilidad de "
        "citas de fisioterapia. Las respuestas JSON se validan también en servidor.",
    ],
    "7.6. Emails automáticos (≥3)": [
        "Con PHPMailer/SMTP envío, entre otros: confirmación de cuenta, avisos de reserva/cancelación "
        "o clase suspendida, y recuperación de acceso / respuesta a contacto. La plantilla y el envío "
        "viven en helpers; la config MAIL_* está en .env (sin secretos aquí).",
    ],
    "7.7. Pagos con Stripe": [
        "La contratación de planes usa Stripe (Payment Element / intentos) en modo test: el socio elige "
        "plan en /pago, confirma y la app actualiza la suscripción tras el resultado. Documento claves "
        "solo como variables de entorno; evidencia en capturas del apartado 7.10 y 8.2.",
    ],
    "7.8. Diseño responsive (Tailwind)": [
        "La UI se maqueta con Tailwind (build a CSS) para paneles y tablas usables en móvil, tablet y PC. "
        "Cabecera, grids tipo bento y formularios comparten la paleta de marca. El CSS generado se sirve "
        "en producción; compruebo breakpoints en las pruebas del apartado 8.4.",
    ],
    "7.9. Configuración SMTP, base de datos y hosting (sin secretos)": [
        "En HelioHost configuro dominio/PHP, importo la BD, subo el código y creo .env (APP_URL, DB_*, "
        "MAIL_*, Stripe test). No incluyo contraseñas en la memoria. El detalle operativo está en el 9.2; "
        "los fallos reales, en el 12.",
    ],
    "7.10. Evidencias (capturas)": [
        "Selección de capturas del despliegue público y de procesos clave (correo, Stripe, responsive, "
        "admin). El resto de pantallas está en el 6.8; aquí solo acredito implementación.",
    ],
    "8. Pruebas y calidad": [
        "Resumo la estrategia de prueba, casos con capturas, validaciones, responsive, accesibilidad "
        "básica, encuesta piloto, indicadores e incidencias de seguimiento.",
    ],
    "8.1. Estrategia de pruebas": [
        "Pruebas manuales exploratorias y de aceptación por rol, centradas en login, reservas, pagos test, "
        "correos, paneles admin/monitor/fisio y responsive. Priorizo caminos críticos del pliego; "
        "los fallos relevantes se documentan en Issues y en el apartado 12.",
    ],
    "8.2. Informe de pruebas (≥5, con capturas)": [
        "Documenté ≥5 casos con resultado y captura (login/roles, reserva, pago Stripe test, correo, "
        "gestión admin u otros). El detalle ampliado puede ir al Anexo D; aquí dejo el informe con evidencias.",
    ],
    "8.3. Validaciones FE/BE y notificaciones": [
        "El cliente muestra errores inmediatos; el servidor vuelve a validar siempre (email, DNI, plazas, "
        "CSRF, etc.). Las notificaciones (flash/UI y correo) confirman al usuario el resultado de la acción.",
    ],
    "8.4. Pruebas responsive (móvil, tablet, PC)": [
        "Revisé inicio y paneles en anchos típicos de móvil, tablet y escritorio. Navegación y formularios "
        "siguen usables; las capturas acreditan el comportamiento.",
    ],
    "8.5. Accesibilidad (WCAG básica)": [
        "Apliqué buenas prácticas básicas: lang=\"es\", etiquetas en formularios, contraste razonable, "
        "foco visible y roles/ARIA en modales cuando aplica. No es una auditoría formal WCAG completa.",
    ],
    "8.6. Encuesta de satisfacción": [
        "Hice un piloto breve (pocas respuestas) sobre claridad y facilidad de uso. Resultados y formulario "
        "en capturas; el detalle estadístico está en el Anexo E.",
    ],
    "8.7. Indicadores de calidad y checklist": [
        "Marco el cumplimiento frente a requisitos del pliego y RA (app pública, roles, CRUD, pagos test, "
        "correos, evidencias). La checklist cruzada está también en el Anexo H.",
    ],
    "8.8. Gestión de incidencias (Issues / Trello)": [
        "Seguí el trabajo con Issues (y tablero cuando aplica): SMTP, hosting, Stripe, CSRF/UI, etc. "
        "Cada incidencia grave tiene causa, solución y captura; el relato técnico está en el 12.",
    ],
    "9. Implantación y distribución": [
        "Cubro requisitos, despliegue en HelioHost, empaquetado, datos demo, backups y cumplimiento del pliego.",
    ],
    "9.1. Requisitos de instalación": [
        "PHP compatible con el hosting, MySQL/MariaDB, extensiones habituales (pdo_mysql, openssl, etc.), "
        "Composer en desarrollo, cuenta SMTP y claves Stripe test. Dominio/subdominio con DocumentRoot en public/.",
    ],
    "9.2. Manual técnico de despliegue": [
        "Pasos resumidos: subir código, Composer si procede, importar SQL, crear .env, apuntar el vhost a "
        "public/, comprobar SMTP y Stripe test, y verificar login con cuentas demo. Capturas del panel del hosting.",
    ],
    "9.3. Empaquetado y entrega digital": [
        "Entrega por repositorio Git más paquete/documentación de la memoria. Excluyo .env, vendor generable "
        "y secretos; incluyo README con arranque local y notas de HelioHost.",
    ],
    "9.4. Carga inicial / datos demo": [
        "Scripts/SQL de demo crean roles, planes, actividades y usuarios de prueba para demostrar la app "
        "sin datos reales. Tras importar, se validan logins de cada perfil.",
    ],
    "9.5. Plan de copias de seguridad": [
        "Copia periódica de la BD (export SQL) y del código/.env en almacenamiento separado. Antes de "
        "cambios grandes, backup manual. Relacionado con el riesgo de pérdida de datos del apartado 11.",
    ],
    "9.6. Cumplimiento del pliego (app pública, CRUD, roles)": [
        "La app está publicada, con CRUD de gestión, roles diferenciados y flujos de negocio exigidos "
        "(reservas, pagos test, correos). Las capturas de este apartado lo evidencian.",
    ],
    "10. Documentación de usuario": [
        "Guía breve por rol, errores frecuentes y ayudas contextuales de la interfaz.",
    ],
    "10.1. Manual de usuario por rol (cliente, monitor, admin, fisio)": [
        "Cliente: registro/login, plan, horario, reservas, QR y fisio. Monitor: clases, faltas y reportes. "
        "Admin: paneles CRUD, KPIs y seguridad. Fisio: citas pendientes/confirmadas. Detalle visual en 6.8.",
    ],
    "10.2. Errores habituales y soluciones": [
        "Login fallido (credenciales/confirmación), reserva sin plazas o sin plan, pago test mal hecho, "
        "correo no recibido (spam/SMTP). Indico la causa típica y el siguiente paso en cada caso.",
    ],
    "10.3. Ayuda contextual / tooltips": [
        "La UI incluye textos de ayuda, estados en horario y mensajes flash tras acciones. Complementan "
        "este manual sin sustituir la validación de servidor.",
    ],
    "10.4. Informes / listados (opcional)": [
        "Los listados operativos (clientes, actividades, solicitudes/reportes, feedback) viven en el panel "
        "admin; no genero un módulo extra de reporting fuera de esos CRUD.",
    ],
    "11. Riesgos y prevención": [
        "Principales riesgos: correo/SMTP (R1), dependencia del hosting (R2), pagos/test Stripe (R3) y "
        "pérdida de datos (R4). Mitigo con pruebas tempranas, .env, backups y Issues. El plan de copia "
        "se detalla también en 9.5 / 11.1.",
    ],
    "11.1. Plan de copias de seguridad": [
        "Export SQL + copia de ficheros/.env antes de cambios y de forma periódica; restauración probada "
        "en entorno de prueba cuando es posible.",
    ],
    "12. Incidentes y problemas reales del desarrollo": [
        "Incidentes reales del desarrollo (SMTP, hosting, BD, CSRF/sesiones, Stripe, Tailwind). "
        "Cada subapartado resume síntoma, causa y solución; las capturas son evidencia.",
    ],
    "12.1. Correos / SMTP": [
        "INC-01: los correos no llegaban o Gmail los rechazaba porque el SMTP de HelioHost no estaba "
        "operativo solo con MAIL_*. Solución: activar correo en el hosting, ajustar MAIL_* y verificar "
        "con envío de prueba. Prevención: validar SMTP antes de demo de registro/reservas.",
    ],
    "12.2. Despliegue / hosting": [
        "INC-02: rutas/DocumentRoot y permisos en HelioHost/Plesk daban 404 o pantalla en blanco hasta "
        "apuntar a public/, subir vendor o instalar dependencias y revisar PHP. Solución documentada en 9.2.",
    ],
    "12.3. Base de datos / migraciones idempotentes": [
        "INC-03: imports repetidos o esquemas a medias rompían demos. Unifiqué SQL/demo idempotente o "
        "reimportación limpia y comprobé tablas clave tras cada despliegue.",
    ],
    "12.4. Sesiones, CSRF y seguridad": [
        "INC-04: fallos de POST por token CSRF ausente/caducado o sesión expirada en formularios largos. "
        "Unifiqué helpers de token, mensajes claros y regeneración de sesión en login.",
    ],
    "12.5. Pagos Stripe": [
        "INC-05: claves/test mal cargadas o tarjeta distinta de 4242… impedían capturas de éxito. "
        "Dejé Stripe test en .env y el flujo /pago documentado con capturas de error y OK.",
    ],
    "12.6. UI responsive / Tailwind build": [
        "INC-06: estilos rotos si no se regeneraba el CSS de Tailwind tras cambios. Automatiné/documenté "
        "el build y verifiqué móvil/tablet/PC (apartado 8.4).",
    ],
    "12.7. Otros incidentes": [
        "Otros ajustes menores (rutas, mensajes UI, datos demo) se resolvieron en Issues sin bloquear "
        "la entrega; no los detallo aquí para no alargar la memoria.",
    ],
    "13. Conclusiones": [
        "Cierro con objetivos cumplidos, desviaciones, líneas futuras y valoración personal.",
    ],
    "13.1. Consecución de objetivos": [
        "He entregado una app web MVC publicada, con roles, reservas, planes/Stripe test, correos, "
        "QR de acceso y paneles de gestión, alineada con el pliego y documentada en esta memoria.",
    ],
    "13.2. Desviaciones respecto al plan": [
        "El calendario se tensionó sobre todo por SMTP/hosting y pulido de UI/pagos. Prioricé lo crítico "
        "del pliego frente a extras; el Gantt refleja esos reajustes.",
    ],
    "13.3. Líneas futuras": [
        "Mejoras posibles: facturación más completa, notificaciones push, más automatización de pruebas, "
        "observabilidad y endurecimiento de seguridad/reputación de correo en producción real.",
    ],
    "13.4. Valoración personal": [
        "El proyecto me ha obligado a unir DAW, despliegue real e integraciones (mail/Stripe). "
        "Mantener scope y documentar incidencias ha sido tan importante como programar.",
    ],
    "14. Anexos": [
        "Material de apoyo: CU detallados, diagramas, capturas, pruebas, encuesta, presupuesto, legal y checklist RA.",
    ],
    "Anexo A. Casos de uso detallados": [
        "El catálogo y el detalle de los CU críticos (p. ej. alta/login, contratar plan/pago, reservar plaza) "
        "están en el apartado 6.1. Aquí no repito fichas completas para no duplicar páginas: remito a 6.1 "
        "y a los diagramas del Anexo B / apartado 6.",
    ],
    "Anexo B. Diagramas (UML, E/R, Gantt)": [
        "Copia de apoyo de los diagramas principales ya presentados en el apartado 6 (casos de uso, clases, "
        "secuencias, E/R) y planificación Gantt.",
    ],
    "Anexo C. Capturas de pantallas": [
        "Índice breve de capturas en docs/capturas_ui/ usadas en 6.8, 7.10 y 8–12. No reimprimó aquí "
        "todas las pantallas para ahorrar extensión.",
    ],
    "Anexo D. Informe de pruebas completo": [
        "Amplía el informe del 8.2 si se requiere el detalle caso a caso; en el cuerpo se mantienen "
        "los ≥5 casos con captura exigidos.",
    ],
    "Anexo E. Encuesta y resultados": [
        "Formulario y resultados del piloto de satisfacción (apartado 8.6).",
    ],
    "Anexo F. Presupuesto / financiación": [
        "Costes orientativos de demo/hosting/herramientas (sin monetizar el desarrollo académico).",
    ],
    "Anexo G. Documento legal (RGPD, cookies, PRL)": [
        "Textos orientativos de privacidad/cookies y notas PRL para el contexto académico. "
        "Antes de un uso comercial real habría que revisarlos con asesoramiento adecuado.",
    ],
    "Anexo H. Checklist RA1–RA4 (cumplimiento)": [
        "Tabla resumen de evidencias frente a resultados de aprendizaje / pliego, con remisión a apartados.",
    ],
    # 15. Bibliografía: no resumir (conservar referencias)
}


def set_run_font(run, size=12):
    run.font.name = FONT
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)


def set_paragraph_text(p: Paragraph, text: str, size=12):
    # clear runs
    for r in p.runs:
        r.text = ""
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=size)
    else:
        run = p.add_run(text)
        set_run_font(run, size=size)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15


def insert_after(paragraph: Paragraph, text: str, size=12) -> Paragraph:
    new_el = OxmlElement("w:p")
    paragraph._element.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    set_paragraph_text(np, text, size=size)
    return np


def delete_paragraph(p: Paragraph):
    el = p._element
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def has_drawing(p: Paragraph) -> bool:
    return bool(p._element.xpath(".//a:blip") or p._element.xpath(".//w:drawing"))


def has_table_following_heading(doc, start_idx, end_idx):
    # tables are not in paragraphs; handled separately if needed
    return False


def is_caption(t: str) -> bool:
    return t.startswith("Figura ") or t.startswith("Tabla ") or t.startswith("Fig.")


def is_keep_short_label(t: str) -> bool:
    # bullets already short like "Token CSRF..." under 7.4 — drop duplicates when summarizing
    return False


def section_key(title: str) -> str | None:
    t = title.strip()
    if t in SUMMARIES:
        return t
    # TOC sometimes adds page tabs — already stripped
    for k in SUMMARIES:
        if t == k or t.startswith(k + "\t"):
            return k
    return None


def iter_body_headings(doc: Document):
    started = False
    for p in doc.paragraphs:
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if not st.startswith("Heading"):
            continue
        if t.startswith("7.") or t == "7. Implementación":
            started = True
        if not started:
            continue
        yield p, section_key(t)


def all_headings_from_7(doc: Document) -> list[tuple[int, Paragraph, str | None]]:
    """Todas las cabeceras desde §7 (incluye las sin resumen, p. ej. bibliografía)."""
    out = []
    started = False
    for i, p in enumerate(doc.paragraphs):
        st = p.style.name if p.style else ""
        t = p.text.strip()
        if not st.startswith("Heading"):
            continue
        if t.startswith("7.") or t == "7. Implementación":
            started = True
        if not started:
            continue
        out.append((i, p, section_key(t)))
    return out


def clear_section_by_key(doc: Document, key: str) -> Paragraph | None:
    heads = all_headings_from_7(doc)
    idx = None
    for n, (i, p, k) in enumerate(heads):
        if k == key:
            idx = n
            break
    if idx is None:
        return None
    start_i = heads[idx][0]
    # Cortar en la siguiente cabecera real (aunque no tenga resumen)
    end_i = heads[idx + 1][0] if idx + 1 < len(heads) else len(doc.paragraphs)
    to_del = []
    for j in range(start_i + 1, end_i):
        p = doc.paragraphs[j]
        st = p.style.name if p.style else ""
        if st.startswith("Heading"):
            continue
        t = p.text.strip()
        pPr = p._element.find(qn("w:pPr"))
        if pPr is not None and pPr.find(qn("w:sectPr")) is not None:
            continue
        if has_drawing(p) or is_caption(t):
            continue
        to_del.append(p)
    for p in to_del:
        delete_paragraph(p)
    for _i, p, k in all_headings_from_7(doc):
        if k == key:
            return p
    return None


def summarize_doc(doc: Document) -> int:
    keys_in_doc = []
    for _i, _p, k in all_headings_from_7(doc):
        if k and k not in keys_in_doc:
            keys_in_doc.append(k)

    replaced = 0
    for key in reversed(keys_in_doc):
        h = clear_section_by_key(doc, key)
        if h is None:
            print("WARN no heading", key)
            continue
        for text in reversed(SUMMARIES[key]):
            insert_after(h, text)
        replaced += 1
        print("OK", key)
    return replaced


def refresh_toc(doc: Document):
    # Import rebuild without re-running whole pagination if possible
    sys.path.insert(0, str(ROOT / "scripts"))
    from add_toc_pagination import rebuild_index_and_pagination

    rebuild_index_and_pagination(doc)
    print("TOC regenerado (actualizar campos al abrir Word)")


def main():
    doc = Document(str(DOC))
    n = summarize_doc(doc)
    refresh_toc(doc)
    try:
        doc.save(str(DOC))
        print("Saved", DOC, "sections", n)
        if DOC_CU.exists():
            shutil.copy2(DOC, DOC_CU)
    except PermissionError:
        doc.save(str(DOC_CU))
        print("LOCKED ->", DOC_CU, "sections", n)


if __name__ == "__main__":
    main()
