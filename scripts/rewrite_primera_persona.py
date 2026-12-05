# -*- coding: utf-8 -*-
"""Reescribe narración de la memoria a primera persona (experiencias del autor)."""
from pathlib import Path

from docx import Document

PATHS = [
    Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno.docx"),
    Path(r"C:\xampp\htdocs\proyecto-gym\docs\Memoria_Spartum_relleno_cu.docx"),
]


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


REPLACEMENTS = {
    127: (
        "Spartum es una aplicación web para la gestión de un gimnasio de barrio en Lepe (Huelva). "
        "La he desarrollado como trabajo de ciclo formativo de grado superior DAW para digitalizar "
        "reservas de clases, suscripciones, roles de personal y atención de fisioterapia en un único sitio público, "
        "con marca e identidad propias. La he construido con PHP en arquitectura MVC, MySQL, Tailwind CSS, "
        "PHPMailer para el correo y Stripe en modo prueba para el cobro de planes. Está desplegada en HelioHost "
        "(https://antoniojesusmora.helioho.st) con datos de demostración y cuentas por rol. Los actores principales "
        "son el socio (cliente), el monitor, el administrador y el fisioterapeuta, además del visitante sin sesión. "
        "Entre las funciones que destaco figuran el registro con confirmación por email, la inscripción a actividades, "
        "el control de faltas, el acceso con QR, el contacto con respuesta del admin y la recuperación de cuenta. "
        "En esta memoria recojo el análisis y diseño (casos de uso, UML, modelo E/R), la implantación y el empaquetado, "
        "las pruebas de calidad, una encuesta piloto de satisfacción y los incidentes reales que me encontré en el "
        "desarrollo (SMTP, hosting, CSRF, Stripe y UI responsive). El resultado es una aplicación usable, demostrable "
        "ante tribunal y alineada con los requisitos del pliego del ciclo DAW."
    ),
    130: (
        "Los centros deportivos pequeños suelen combinar WhatsApp, hojas de cálculo y cobros manuales. "
        "Eso genera errores de plaza, poca trazabilidad de pagos y dificultad para coordinar monitores y fisioterapia. "
        "Con Spartum he querido ofrecer una web propia, sencilla y desplegable, que concentre horarios, socios, planes "
        "y personal sin depender de una suite internacional cara o genérica."
    ),
    131: (
        "Para mí el proyecto justifica su interés académico (integrar lo trabajado en DAW: servidor, BD, front, pagos y hosting) "
        "y de negocio (mejorar la operación de un gimnasio local con marca propia: Spartum)."
    ),
    133: (
        "Planteo Spartum como un centro deportivo privado de proximidad (gimnasio en Lepe), orientado a socios particulares. "
        "No es una cadena franquiciada ni un ayuntamiento: el modelo es empresa / negocio local con administración interna, "
        "monitores y, opcionalmente, servicio de fisioterapia asociada al plan."
    ),
    223: (
        "Elegí HelioHost por coste, PHP adecuado y porque me permitía una experiencia real de despliegue en el ciclo."
    ),
    226: "Mis propios recursos (caso actual).",
    245: (
        "Seleccioné la opción C por control del código, coste, alineación con el pliego y aprendizaje del ciclo."
    ),
    252: (
        "He seguido un enfoque iterativo e incremental, con bloques funcionales (épicas) que incluyen desarrollo, "
        "testeo y documentación en cada ciclo."
    ),
    257: "Hardware: mi PC de desarrollo; servidor de hosting para el despliegue.",
    302: (
        "He utilizado GitHub para el control de versiones del código fuente, con commits frecuentes a lo largo del desarrollo. "
        "La organización por ramas y revisiones forma parte de mi metodología de trabajo en el proyecto."
    ),
    309: (
        "He identificado los casos de uso a partir de los actores (cliente, monitor, administrador, fisioterapeuta y sistema de correo) "
        "y de los flujos que implementé en Spartum. A continuación presento el catálogo (≥10) y el detalle de tres casos críticos: "
        "registro con confirmación, reserva de clase y contratación/pago de plan con Stripe. El resto lo amplío en el Anexo A."
    ),
    387: (
        "Documento únicamente las dos funcionalidades de mayor peso: reserva de plaza (CU04) y contratación/pago con Stripe (CU03). "
        "Las figuras se muestran en página apaisada a ancho completo."
    ),
    673: (
        "He comprobado la página de inicio en HelioHost a tres anchos: PC (~1366px), tablet (~768px) y móvil (~390px). "
        "Con Tailwind, el menú pasa a hamburguesa en pantallas pequeñas y el contenido se reorganiza sin perder usabilidad."
    ),
    683: (
        "He revisado la interfaz frente a criterios básicos de WCAG 2.1 (perceptible y operable). Las imágenes informativas llevan "
        "texto alternativo (alt); los botones y enlaces muestran texto visible (p. ej. «Ver planes», «Entrar»). Además: idioma de página "
        '(lang="es"), etiquetas en formularios, aria-label en menú hamburguesa y cierres de modal, aria-current en la navegación activa, '
        "iconos decorativos con aria-hidden y foco visible en botones (outline naranja)."
    ),
    692: (
        "He realizado una encuesta piloto de satisfacción (n = 5) en el entorno de demostración (HelioHost / local), con perfiles de socio, "
        "monitor y visitante. Seis ítems en escala 1–5 más un comentario libre. El detalle completo (cuestionario y respuestas) está en el Anexo E."
    ),
    790: (
        "Compruebo el cumplimiento de los requisitos principales del pliego (RA): aplicación publicada, operaciones CRUD suficientes y roles diferenciados. "
        "El detalle de calidad está en el §8.7; el checklist formal RA1–RA4 lo amplío en el Anexo H."
    ),
    873: (
        "Identifico los riesgos principales del despliegue y operación de Spartum (hosting, correo, datos, pagos y seguridad de sesión). "
        "Para cada uno indico impacto, probabilidad estimada y medida preventiva. Los incidentes que ya me ocurrieron los detallo en el §12; "
        "el plan de backup en el §11.1 y el §9.5."
    ),
    884: (
        "En esta sección documento los problemas más relevantes que me surgieron durante el desarrollo: contexto, síntoma, causa, solución y aprendizaje. "
        "Me sirve para demostrar el trabajo real del proyecto más allá del código «ya funcionando»."
    ),
    891: (
        "Causa: en HelioHost el correo depende de la configuración del proveedor (servicio SMTP, permisos, reputación). "
        "Solo definir MAIL_* en la app no bastaba si el servidor no autorizaba el envío; yo no tenía acceso root para completar todos los ajustes."
    ),
    980: (
        "Con este apartado cierro el proyecto Spartum: en qué medida he cumplido los objetivos, qué se desvió de mi plan, "
        "qué líneas dejo abiertas y una valoración personal del proceso."
    ),
    988: (
        "En conjunto considero alcanzado el objetivo general: disponer de una web usable, desplegada y demostrable, "
        "alineada con los RA del ciclo DAW."
    ),
    994: (
        "Gestión de tareas: usé GitHub Issues en lugar de un tablero Trello dedicado (§8.8); el §5.4 queda como mejora documental."
    ),
    1188: (
        "He aplicado una revisión WCAG 2.1 básica (§8.5). No constituye auditoría formal ni certificación AA completa."
    ),
    247: (
        "Considero el proyecto viable técnica, económica y operativamente para el alcance académico y de demo pública. "
        "Los riesgos (correo, hosting, datos) los tengo identificados (§11) y parcialmente mitigados. "
        "La viabilidad legal requiere completar el Anexo G (textos RGPD) antes de un uso comercial real. "
        "En el contexto DAW, Spartum me parece una solución adecuada y ya la he demostrado en HelioHost."
    ),
    294: (
        "He gestionado las tareas e incidencias con GitHub Issues sobre el repositorio Antonio2403/proyecto-gym "
        "(sin tablero Trello). Las épicas del Gantt las reflejo como trabajo por bloques; los bugs los registro "
        "como Issues (flujo en §8.8)."
    ),
    312: (
        "Los casos CU02, CU05–CU14 los documento con el mismo formato en el Anexo A. "
        "El diagrama de casos de uso global lo incluyo en §6.2."
    ),
    466: (
        "Elegí el stack de Spartum con dos criterios: adecuación técnica al tipo de aplicación y uso de herramientas "
        "y lenguajes que he trabajado en el ciclo formativo de Desarrollo de Aplicaciones Web. Así me apoyo en un stack "
        "conocido, realista y suficiente para construir una solución completa de gestión de gimnasio."
    ),
    467: (
        "En el lado servidor he utilizado PHP, porque es el lenguaje base del grado y encaja de forma natural en una "
        "aplicación web con patrón MVC, sesiones, formularios, rutas, control de acceso por roles y conexión con base "
        "de datos. Además me permite organizar la lógica del proyecto de manera clara mediante controladores, modelos, "
        "vistas y helpers propios."
    ),
    622: (
        "He trabajado en local (XAMPP) para desarrollo rápido y en el despliegue público en HelioHost para la validación "
        "final, con cuentas demo y Stripe en modo prueba. Considero una prueba superada cuando el flujo termina en el "
        "estado esperado (dato guardado, redirección correcta, mensaje claro o correo enviado) y fallida cuando aparece "
        "un error no controlado, un permiso incorrecto o un resultado distinto al previsto."
    ),
    623: (
        "El detalle de casos concretos, con resultado y capturas, lo recojo en el apartado 8.2. Las incidencias más "
        "relevantes que me surgieron durante este proceso de prueba y error las documento también en el apartado de "
        "incidentes del proyecto."
    ),
    625: (
        "A continuación documento seis pruebas representativas que he realizado sobre Spartum (entorno demo / HelioHost "
        "y Stripe en modo prueba). Cada caso indica objetivo, pasos, resultado esperado, resultado obtenido y evidencia "
        "gráfica. Incluyo tanto pruebas de éxito como un fallo controlado de pago, coherente con la estrategia de prueba "
        "y error descrita en el apartado 8.1."
    ),
}


def rewrite(path: Path) -> int:
    d = Document(str(path))
    local = dict(REPLACEMENTS)
    changed = 0

    t156 = d.paragraphs[156].text.strip()
    if t156.startswith("Se contrastan"):
        local[156] = t156.replace(
            "Se contrastan dos referencias habituales en el sector fitness con la aproximación Spartum:",
            "Contraste dos referencias habituales en el sector fitness con mi aproximación en Spartum:",
            1,
        )

    t896 = d.paragraphs[896].text.strip()
    if t896.startswith("Aprendizaje:") and "HelioHost resolvió" in t896:
        local[896] = (
            "Aprendizaje: en producción el email no es solo código PHPMailer; depende de permisos y reputación del servidor. "
            "Con HelioHost resolví hosting + correo, pero tuve que coordinarme con el proveedor. Relacionado con el riesgo R1 (§11)."
        )

    t978 = d.paragraphs[978].text.strip()
    if t978.startswith("No aplica"):
        local[978] = (
            "No aplica. Los incidentes relevantes del desarrollo quedan documentados en los apartados 12.1 a 12.6 "
            "(SMTP, hosting, base de datos, CSRF, Stripe y UI/Tailwind). No registro incidencias adicionales "
            "fuera de ese núcleo."
        )

    for idx, new in local.items():
        if idx >= len(d.paragraphs):
            print("WARN idx", idx, path.name)
            continue
        if d.paragraphs[idx].text.strip() == new.strip():
            continue
        set_text(d.paragraphs[idx], new)
        changed += 1

    if len(d.tables) > 4:
        set_cell(d.tables[4].rows[4].cells[1], "Yo (DAW)")
        set_cell(d.tables[4].rows[5].cells[1], "Mi repo (público/privado)")
        changed += 2
    if len(d.tables) > 26:
        set_cell(d.tables[26].rows[5].cells[3], "Herramientas libres / mías")
        changed += 1

    for i, p in enumerate(d.paragraphs):
        t = p.text
        low = t.lower()
        if "espacio para firmas" in low:
            continue
        if "por alumno" in low:
            continue
        newt = t
        newt = newt.replace("el alumno no tenía", "yo no tenía")
        newt = newt.replace("del alumno;", "mío;")
        newt = newt.replace("del alumno.", "mío.")
        newt = newt.replace("del alumno ", "mío ")
        newt = newt.replace("promotor / alumno", "míos")
        if newt != t:
            set_text(p, newt)
            changed += 1

    d.save(str(path))
    return changed


def main() -> None:
    for path in PATHS:
        if not path.exists():
            print("SKIP missing", path)
            continue
        n = rewrite(path)
        print("saved", path.name, "edits~", n)

    d = Document(str(PATHS[0]))
    print("--- remaining alumno ---")
    for i, p in enumerate(d.paragraphs):
        if "alumno" in p.text.lower():
            print(i, p.text[:180])
    for ti, t in enumerate(d.tables):
        for ri, row in enumerate(t.rows):
            for ci, cell in enumerate(row.cells):
                if "alumno" in cell.text.lower():
                    print(f"T{ti}r{ri}c{ci}", cell.text[:100])
    print("sample 223:", d.paragraphs[223].text)
    print("sample 891:", d.paragraphs[891].text[:160])
    print("sample 127:", d.paragraphs[127].text[:120])


if __name__ == "__main__":
    main()
