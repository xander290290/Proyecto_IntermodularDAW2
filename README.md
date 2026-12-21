# Proyecto Intermodular DAW2

## Web del centro educativo e Intranet de gestión docente

Proyecto Intermodular del CFGS de Desarrollo de Aplicaciones Web (DAW), curso 2026/2027.

> **Fuente principal:** Memoria Técnica del Proyecto Intermodular DAW.  
> **Referencia de API:** documento de endpoints de ejemplo del proyecto equivalente del Centro Médico Santa Rosa de Lima.

---

## 1. Descripción general

El proyecto consiste en desarrollar **dos productos digitales independientes** para el centro educativo:

1. **Web pública e informativa del centro**, dirigida a familias, alumnado y comunidad educativa.
2. **Intranet privada de gestión docente**, destinada al profesorado y al equipo directivo.

La memoria establece que ambos sistemas **no deben compartir base de datos, sesión ni autenticación**. El único punto de conexión previsto es un enlace desde la web hacia la intranet, por ejemplo mediante un botón `Acceso intranet`.

La intranet es una aplicación transaccional y protegida, mientras que la web pública está orientada a contenidos, noticias, documentos, enseñanzas, programas y trámites.

---

## 2. Autor

| Autor | Responsabilidad |
|---|---|
| Alexander Steven Ayala Chavez | Análisis, diseño, desarrollo (backend y frontend), modelo de datos, pruebas, documentación y despliegue |

> Proyecto desarrollado de forma individual.

---

## 3. Arquitectura global

```text
                         PROYECTO INTERMODULAR DAW2
                                    |
                 +------------------+------------------+
                 |                                     |
          WEB PÚBLICA                              INTRANET
          informativa                           transaccional
                 |                                     |
        PHP sin framework                     FastAPI (Python)
                 |                                     |
          MySQL / MariaDB                         MongoDB
                 |                                     |
       API /api/public/v1                   API /api/intranet/v1
        (solo lectura)                 (JWT + sesiones en MongoDB)
                 |                                     |
       Frontend Astro (Node)            PWA React + TypeScript + Vite
                 |                                     |
                 +---- enlace "Acceso intranet" ------>+
```

Los dos sistemas son independientes: cada uno tiene su propia base de datos, su propia API y su propio despliegue. No comparten sesión ni autenticación.

### Estructura del repositorio

```text
.
├── apps/
│   ├── web-publica/
│   │   ├── backend/     API PHP + MySQL (Docker Compose)
│   │   └── frontend/    Sitio Astro
│   └── intranet/
│       ├── backend/     API FastAPI + MongoDB, tests con pytest
│       └── frontend/    PWA React + TypeScript
└── docs/
    ├── Endpoints/               Propuesta de endpoints
    ├── Instrucciones_Proyecto/  Memoria técnica
    └── intranet/                Modelo de datos y temporalización de la intranet
```

### Tecnologías

| Parte | Backend | Base de datos | Frontend |
|---|---|---|---|
| Web pública | PHP 8 sin framework | MySQL | Astro (Node) |
| Intranet | FastAPI, PyJWT, pwdlib (Argon2) | MongoDB 7 | React 19, TypeScript, Vite, PWA |

---

## 4. Instalación y puesta en marcha

Los dos proyectos se desarrollan y ejecutan en **Windows**. Todos los comandos están escritos para **PowerShell** y parten de la carpeta raíz del repositorio.

### Requisitos

- Git
- Docker Desktop (con Docker Compose)
- Node.js LTS y npm
- Python 3.12 o superior (compruébalo con `py --version`)

```powershell
git clone https://github.com/xander290290/Proyecto_IntermodularDAW2.git
Set-Location Proyecto_IntermodularDAW2
```

> Los ficheros `.env` **no se suben al repositorio**. Cada carpeta tiene un `.env.example`: cópialo a `.env` y rellena los valores. Usa contraseñas y claves propias y largas.

### 4.1 Web pública

```powershell
Set-Location apps\web-publica\backend
Copy-Item .env.example .env                       # Rellena DB_PASSWORD y DB_ROOT_PASSWORD
Copy-Item ..\frontend\.env.example ..\frontend\.env
docker compose up --build -d
```

- API: <http://127.0.0.1:8080/api/public/v1/health>
- Sitio: <http://127.0.0.1:4321/>

Detalles en [apps/web-publica/backend/README.md](apps/web-publica/backend/README.md) y [apps/web-publica/frontend/README.md](apps/web-publica/frontend/README.md).

### 4.2 Intranet

Backend:

```powershell
Set-Location apps\intranet\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1                       # Si se bloquea: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
pip install -r requirements.txt
Copy-Item .env.example .env                       # Rellena SECRET_KEY e INITIAL_ADMIN_*
pytest                                            # Tests unitarios (no necesitan MongoDB)
docker compose up -d                              # MongoDB en el puerto 27017
uvicorn app.main:app --reload
```

- API: <http://127.0.0.1:8000> (Swagger en `/docs`)
- Smoke test contra MongoDB real: `python tests\smoke_mongodb.py`

Frontend (en otra terminal, desde la raíz del repositorio):

```powershell
Set-Location apps\intranet\frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

- PWA: <http://localhost:5173>

Detalles en [apps/intranet/backend/README.md](apps/intranet/backend/README.md) y [apps/intranet/frontend/README.md](apps/intranet/frontend/README.md).

---

## 5. Estado del proyecto

- **Web pública:** API de solo lectura (`pages`, `news`, `programs`, `health`) y páginas Astro. Pendiente: backoffice con sesión.
- **Intranet:** autenticación JWT con sesiones en MongoDB, usuarios, roles, auditoría y tests; frontend con login y gestión de usuarios y roles. Pendiente: módulos de la fase 2.

---

## 6. Licencia

Distribuido bajo licencia **MIT**. Ver [LICENSE](LICENSE).
