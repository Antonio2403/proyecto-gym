# Entrega final — Proyecto DAW 2026/2027

| Campo | Valor |
|--------|--------|
| **Alumno** | Antonio Jesús Sánchez Mora |
| **Ciclo / curso** | CFGS DAW · 2º · PDAWE |
| **Proyecto** | **Spartum** — sistema de gestión de gimnasio |
| **Centro** | IES La Arboleda (Lepe, Huelva) |
| **Despliegue** | https://antoniojesusmora.helioho.st |
| **Repositorio** | https://github.com/Antonio2403/proyecto-gym.git |

---

## 1. Enlace Drive del proyecto completo


> **URL Drive:** https://drive.google.com/file/d/1YbiQjHeza6E7n7FIPm97vFrMISxKH_Oe/view?usp=sharing




## 2. Listado de documentos

| Nombre del documento | Descripción | Funcionalidad / uso |
|----------------------|-------------|---------------------|
| `docs/Spartum_Memoria_Proyecto.pdf` (o `Memoria_Spartum_relleno.pdf`) | Memoria técnica del proyecto | Documento principal de justificación, análisis, diseño, implementación, pruebas y conclusiones |
| `docs/Gant_Sanchez_Mora_AntonioJesus_ver07.xlsx` | Diagrama de Gantt | Planificación temporal del proyecto (meses / tareas) |
| `docs/diagrama_ER_Spartum.png` | Diagrama entidad-relación | Modelo de datos de Spartum |
| `docs/diagrama_casos_uso_Spartum.png` | Diagrama de casos de uso | Actores y funcionalidades del sistema |
| `docs/diagrama_clases_Spartum.png` | Diagrama de clases | Estructura orientada a objetos / capas del código |
| `docs/secuencia_CU03_pago_stripe.png` | Diagrama de secuencia | Flujo de pago con Stripe |
| `docs/secuencia_CU04_reserva.png` | Diagrama de secuencia | Flujo de reserva de actividad |
| `docs/capturas_ui/` | Capturas de interfaz | Evidencias de UI, roles, responsive, Stripe, correos, etc. |
| `docs/encuesta/encuesta_piloto.md` | Encuesta piloto | Valoración / feedback de usuarios de prueba |
| `docs/incidencias/issues_piloto.md` | Incidencias del piloto | Registro de problemas detectados y seguimiento |
| `docs/cuentas_demo.txt` | Cuentas de demostración | Usuarios y contraseñas para probar roles (admin, monitor, cliente, fisio) |
| `docs/creditos-fotografia.md` | Créditos de imágenes | Procedencia / licencia de fotografías usadas |
| `README.md` | Léeme del repositorio | Arranque local (Composer, CSS, servidor PHP) |
| `scripts/spartum_full_demo.sql` / scripts de import | Datos demo | Carga de base de datos de demostración |
| Código fuente (`app/`, `core/`, `public/`, `routers/`, …) | Aplicación web Spartum | Gestión de socios, monitores, actividades, reservas, planes/Stripe, fisio, QR entrada/salida, faltas, reportes, etc. |



## 3. Instrucciones de manejo e instalación

### 3.1 Requisitos

- PHP **≥ 8.1**
- MySQL / MariaDB
- Composer

### 3.2 Configuración

1. Copia el proyecto a la carpeta del servidor web (XAMPP `htdocs`, HelioHost/Plesk, etc.).
2. Instala dependencias PHP:

```bash
composer install
```

3. Importa la base de datos (SQL de demo en `scripts/` o el volcado que entregues) con phpMyAdmin o:

```bash
php scripts/import_demo_database.php
```

4. Arranque **local** de prueba:

```bash
php -S localhost:8000 router.php
```

Abre `http://localhost:8000`.

### 3.3 Despliegue (HelioHost / Plesk)

1. Sube los ficheros (Git pull o ZIP).
2. Crea la BD MySQL e importa el SQL.
3. Configura `.env` con host, usuario y contraseña del hosting.
4. Asegura que el document root apunta a la raíz del proyecto (donde está `index.php`).
5. URL de referencia del alumno: **https://antoniojesusmora.helioho.st**
