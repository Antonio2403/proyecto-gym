# Memoria del proyecto — Spartum (gestión de gimnasio)

> Documento vivo. Vamos rellenando sección a sección.  
> Marca: `[ ]` pendiente · `[~]` en curso · `[x]` hecha  
> Fuentes de norma: Requisitos RA1–RA4, Normas Proyecto, Guía 2DAW, ejemplo Incidencias / SGP.

---

## Cómo usamos este esquema

1. Elegimos una sección.
2. La redactamos (o la ampliamos) en este archivo / en la memoria final.
3. Dejamos notas, capturas pendientes y evidencias entre corchetes.
4. Los **problemas reales** (correos, hosting, etc.) van en **§12 Incidentes y soluciones**.

---

## Datos de portada (rellenar)

| Campo | Valor |
|--------|--------|
| Título | Spartum — Sistema de gestión de gimnasio |
| Autor | Antonio Jesús Sánchez Mora |
| Centro | IES La Arboleda (Lepe, Huelva) |
| Ciclo / curso | CFGS DAW · 2º · 2025/2026 |
| Inicio Gantt | 05/10/2026 |
| Gantt | `docs/Gant_Sanchez_Mora_AntonioJesus_ver07.xlsx` (Mes 1–3) |
| URL despliegue | https://antoniojesusmora.helioho.st |
| Repo GitHub | https://github.com/Antonio2403/proyecto-gym.git |
| Hosting | HelioHost (~5 € pago único + correo) |
| E/R | `docs/diagrama_ER_Spartum.png` |
| Trello / tablero | *[url si aplica]* |

---

## Índice de la memoria

### 0. Elementos formales
- [x] Portada (Hoja de Proyecto)
- [x] Índice paginado (TOC con hipervínculos; numeración desde el cuerpo)
- [x] Resumen (200–300 palabras)
- [x] Bibliografía / referencias

### 1. Presentación y contexto del proyecto
- [x] 1.1 Introducción y justificación
- [x] 1.2 Tipo de organización (empresa privada / centro deportivo)
- [x] 1.3 Servicio / producto que ofrece Spartum
- [x] 1.4 Necesidad del proyecto (digitalizar reservas, planes, roles, fisio…)
- [x] 1.5 Objetivos generales y específicos
- [x] 1.6 Alcance (qué incluye / qué no incluye)
- [x] 1.7 Estudio de aplicaciones similares (≥2) y comparación
- [x] 1.8 Glosario breve (socio, monitor, sala, suscripción, ticket…)

### 2. Usuarios participantes y roles
- [x] 2.1 Actores principales
  - Cliente / socio
  - Monitor
  - Administrador
  - Fisioterapeuta *(rol adicional)*
- [x] 2.2 Permisos diferenciados por rol (≥3)
- [x] 2.3 Flujos típicos por actor (visión corta)

### 3. Catálogo de requisitos
- [x] 3.1 Requisitos de usuario (≥3)
- [x] 3.2 Requisitos funcionales (≥10) — con trazabilidad a necesidad
- [x] 3.3 Requisitos no funcionales (rendimiento, seguridad, usabilidad, legales)
- [x] 3.4 Requisitos tecnológicos (PHP, MySQL, Tailwind, Stripe, PHPMailer…)
- [x] 3.5 Requisitos de interfaz / UX (responsive, notificaciones, filtros, paginación)
- [x] 3.6 Reglas de negocio (mínimo de clases, bajas, confirmación email, etc.)

#### Borrador de RF (a cerrar con la web real)

| ID | Requisito | Actor | Evidencia en código |
|----|-----------|--------|---------------------|
| RF01 | Registro y confirmación de cuenta por email | Cliente | `UsuarioControlador`, mail SMTP |
| RF02 | Login / logout / sesión con timeout | Todos | `LoginControlador`, `admin_config` |
| RF03 | CRUD clientes (admin) + listados AJAX | Admin | `AdminControlador`, `AdminAjaxControlador` |
| RF04 | CRUD monitores | Admin | rutas `/admin/verMonitores`… |
| RF05 | CRUD suscripciones / planes | Admin | `SubscripcionControlador` |
| RF06 | CRUD actividades (días, recurrente…) | Admin | `ActividadControlador`, `actividad_dias` |
| RF07 | Inscripción / cancelación a actividades | Cliente | `InscripcionControlador` |
| RF08 | Reportes de monitor (crear / aprobar) | Monitor / Admin | `MonitorControlador`, `AdminControlador` |
| RF09 | CRUD salas y materiales | Monitor | `SalaControlador`, `MaterialControlador` |
| RF10 | Pago de plan (Stripe) | Cliente | `PagoControlador` |
| RF11 | Contacto / feedback + respuesta admin | Público / Admin | `FeedbackControlador` |
| RF12 | Recuperación de cuenta (email + tickets recepción) | Cliente / Admin | `RecuperarContrasenaControlador` |
| RF13 | Fisioterapia: citas cliente + panel fisio | Cliente / Fisio | `FisioControlador`, `FisioPanelControlador` |
| RF14 | Acceso al centro / faltas de asistencia | Cliente / Monitor | `AccesoCentroControlador`, `FaltaControlador` |
| RF15 | Baja / reactivación de cuenta | Cliente | `darseDeBaja`, `ReactivarCuentaControlador` |

### 4. Estudio de viabilidad
- [x] 4.1 Viabilidad técnica (stack, hosting, multi-dispositivo)
- [x] 4.2 Viabilidad económica (tabla costes: dominio, hosting, email, Stripe)
- [x] 4.3 Comparativa ≥2 proveedores de hosting
- [x] 4.4 Financiación / ayudas posibles (≥1)
- [x] 4.5 Viabilidad legal (RGPD, cookies, WCAG 2.1, PRL)
- [x] 4.6 Viabilidad operativa
- [x] 4.7 Tendencias (apps fitness, Smart gym, web responsive)
- [x] 4.8 Alternativas de solución y selección
- [x] 4.9 Conclusión: viable / no viable

### 5. Planificación del proyecto
- [x] 5.1 Metodología (ágil + ciclo de vida) — en Word
- [x] 5.2 Recursos HW / SW — en Word
- [x] 5.3 Diagrama de Gantt — `docs/Gant_Sanchez_Mora_AntonioJesus_ver07.xlsx`
  - Inicio: 05/10/2026 · ~11 semanas · oct–dic 2026
  - 16 épicas (cada una con impl. / testeo / documentación)
- [x] 5.4 Gestión de tareas (GitHub Issues; Fig. 5.4-1)
- [x] 5.5 GitHub: ramas, commits, PRs — en Word
- [x] 5.6 Checklist de control de avance — alineado a las 16 épicas

### 6. Análisis y diseño
- [x] 6.1 Casos de uso (≥10; ≥3 críticos detallados) — CU01–CU14; críticos CU01, CU03, CU04 + Anexo A
- [x] 6.2 Diagrama de casos de uso — `diagrama_casos_uso_Spartum.png` insertado
- [x] 6.3 Diagrama de clases (≥6) — `diagrama_clases_Spartum.png` (MVC + dominio)
- [x] 6.4 Diagramas de secuencia (≥2) — solo CU04 reserva + CU03 Stripe
- [x] 6.5 Modelo E/R — diagrama compacto insertado
- [x] 6.6 Diccionario de datos — tablas principales desde SQL real
- [x] 6.7 Arquitectura (MVC PHP, router Bramus, helpers)
- [x] 6.8 Diseño de interfaces (pantallas clave admin / monitor / cliente / fisio)

#### Entidades reales a reflejar en E/R (mínimo)

`usuarios`, `administradores`, `monitores`, `clientes`, `salas`, `materiales`, `actividades`, `actividad_dias`, `inscripciones`, `subscripciones`, `cliente_subscripcion`, `solicitudes` (UI reportes), `comentarios`, `feedback`, `fisioterapeutas`, `citas`, `acceso_centro`, `falta_asistencia`, `recuperacion_cuenta_ticket`, `admin_config`…

### 7. Implementación
- [x] 7.1 Stack y justificación tecnológica
- [x] 7.2 Estructura de carpetas del proyecto
- [x] 7.3 Capas: modelos / controladores / vistas
- [x] 7.4 Seguridad (CSRF, sesiones, hashes, `.htaccess`, validaciones FE/BE)
- [x] 7.5 AJAX (≥2 procesos) — listados admin, horas fisio, etc.
- [x] 7.6 Emails automáticos (≥3; revisable si se añaden más correos)
- [x] 7.7 Pagos (Stripe)
- [x] 7.8 Responsive (Tailwind)
- [x] 7.9 Configuración SMTP, BD y hosting (sin secretos)
- [x] 7.10 Evidencias (capturas) — hosting, correo, Stripe Payment Element, responsive, admin

### 8. Pruebas y calidad
- [x] 8.1 Estrategia de pruebas (prueba y error + niveles habituales)
- [x] 8.2 Informe ≥5 pruebas con capturas (éxito / fallo) — 6 casos
- [x] 8.3 Validaciones FE/BE + notificaciones en pantalla
- [x] 8.4 Responsive en móvil / tablet / PC (texto corto + Fig. 8.4-1/2/3 PC/tablet/móvil inicio HelioHost)
- [x] 8.5 Accesibilidad WCAG básica (alt, botones con texto, lang/ARIA/labels/foco + Fig. 8.5-1/2)
- [x] 8.6 Encuesta de satisfacción (≥1) (piloto n=5 + Fig. 8.6-1/2; detalle Anexo E)
- [x] 8.7 Indicadores de calidad y checklist (tabla Cumple + evidencias §7/§8; Anexo H aparte)
- [x] 8.8 Gestión de incidencias (GitHub Issues; sin Trello; Fig. 8.8-1/2 + tabla §12)

### 9. Implantación y distribución
- [x] 9.1 Requisitos de instalación (tabla PHP≥8.1, ext, MySQL, Composer, SMTP, Stripe, .env)
- [x] 9.2 Manual técnico de despliegue (HelioHost/Plesk + Fig. 9.2-1…5)
- [x] 9.3 Empaquetado / entrega digital (GitHub + tabla paquete; Fig. 9.3-1/2)
- [x] 9.4 Carga inicial / datos demo (SQL + roles; Fig. 9.4-1/2; claves en cuentas_demo.txt)
- [x] 9.5 Plan de copias de seguridad (GitHub + Plesk Export; sin módulo en app; Fig. 9.5-1)
- [x] 9.6 Cumplimiento del pliego (tabla + Fig. 9.6-1…4 app/admin/monitor/cliente)

### 10. Documentación de usuario
- [x] 10.1 Manual de usuario por rol (rutas reales + Fig. 10.1-1…5)
- [x] 10.2 Errores habituales (login+recuperación, CSRF, Stripe, correo…; Fig. 10.2-1…3)
- [x] 10.3 Ayuda contextual / tooltips (form-text, title, confirm; Fig. 10.3-1/2)
- [x] 10.4 Informes/export — **N/A** (sin CSV/PDF; listados en pantalla)

### 11. Riesgos y prevención
- [x] ≥3 riesgos + mitigación (tabla R1–R5: SMTP, hosting, datos, Stripe, CSRF)
- [x] Medidas preventivas (GitHub, §9.2, §8.8, sin secretos en repo)
- [x] 11.1 Plan de backup (remite a §9.5)

### 12. Incidentes y problemas reales del desarrollo *(sección propia)*
> Aquí documentamos lo que “dolió” de verdad. Cada incidente: contexto → síntoma → causa → solución → aprendizaje / evidencia.

- [x] **12.1 Correos / SMTP** (INC-01 HelioHost/Gmail + Fig. 12.1-1)
- [x] **12.2 Despliegue / hosting** (INC-02 .htaccess/HTTPS/APP_URL + Fig. 12.2-1/2)
- [x] **12.3 Base de datos / migraciones** (INC-03 ensureSchemaUpgrades + Fig. 12.3-1)
- [x] **12.4 Sesiones, CSRF y seguridad** (INC-04 POST sin token → 419/404 + Fig. 12.4-1/2)
- [x] **12.5 Pagos Stripe** (INC-05 test/error/plan activo + Fig. 12.5-1…3)
- [x] **12.6 UI responsive / Tailwind build** (INC-06 build+menú + Fig. 12.6-1…3)
- [x] **12.7 Otros** — **N/A** (cubierto en 12.1–12.6)

#### Plantilla por incidente

```text
### INC-XX — Título corto
- Fecha / fase:
- Síntoma:
- Impacto (usuarios / entrega):
- Causa raíz:
- Intentos fallidos:
- Solución aplicada:
- Archivos / configs tocados: (sin contraseñas)
- Evidencia: [captura / log redactado]
- Prevención futura:
```

### 13. Conclusiones
- [x] 13.1 Consecución de objetivos
- [x] 13.2 Desviaciones respecto al plan
- [x] 13.3 Líneas futuras
- [x] 13.4 Valoración personal

### 14. Anexos
- [x] A. Casos de uso detallados (CU02, CU05–CU14; críticos en §6.1.2)
- [x] B. Diagramas (UML, E/R, secuencias + remisión Gantt; Fig. B-1…5)
- [x] C. Capturas de pantallas (índice ui_* + Fig. C-1/2)
- [x] D. Informe de pruebas completo (tabla P1–P6 + remisión §8)
- [x] E. Encuesta y resultados (piloto n=5, cuestionario + tablas + Fig. E-1/2)
- [x] F. Presupuesto / financiación (tabla + remisión §4.2/§4.4)
- [x] G. Documento legal (RGPD, cookies, WCAG, PRL — orientativo académico)
- [x] H. Checklist RA1–RA4 (cumplimiento)

---

## Mapa rápido RA → sección de esta memoria

| RA | Entregable mínimo | Sección |
|----|-------------------|---------|
| RA1.a–b | Contexto + usuarios | §1, §2 |
| RA1.c–f | RF, CRUD≥4, roles≥3, emails, AJAX, filtros, responsive | §3, §7 |
| RA1.g–i | Legal, ayudas, Gantt/Trello | §4, §5, Anexo G |
| RA2.* | Similar apps, despliegue, GitHub, presupuesto, E/R+UML | §1.7, §4–§6, §9 |
| RA3.* | Recursos, SMTP/BD/hosting, riesgos, manual despliegue | §5, §7.9, §9, §11 |
| RA4.* | Checklist, pruebas, encuesta, app pública | §8, §9.6 |

---

## Orden de trabajo propuesto (edición sección a sección)

1. **§1 + §2** — contexto y roles (rápido, da marco)
2. **§3** — catálogo de requisitos (cierra el “qué”)
3. **§12.1 Correos** — documentar el problema grande mientras está fresco
4. **§6** — diseño / E/R / UML
5. **§4 + §5** — viabilidad y planificación
6. **§7** — implementación con capturas
7. **§8 + §11** — pruebas y riesgos
8. **§9 + §10** — despliegue y manuales
9. **§13 + formales + Anexo H** — cierre y checklist RA

---

## Notas de la sesión

- Proyecto real: **Spartum** (`proyecto-gym`), PHP MVC, MySQL, Tailwind, Stripe, PHPMailer.
- Autor (Gantt): **Antonio Jesús Sánchez Mora**.
- Roles implementados: **admin, monitor, cliente, fisio**.
- CRUD claros: usuarios/clientes, monitores, suscripciones, actividades, salas, materiales, fisioterapeutas, feedback…
- Correos previstos en Gantt: registro, reserva→cliente, respuesta contacto, motivacional por faltas, tickets recuperación.
- Problema prioritario a documentar: **correos (SMTP)**.
- Word de trabajo: `docs/Memoria_Spartum.docx`.

**Siguiente paso:** elige sección (recomiendo empezar por **§1 Presentación** o directamente **§12.1 Correos** si quieres dejar el incidente cerrado ya).
