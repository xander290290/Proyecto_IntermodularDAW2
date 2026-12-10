# Intranet Docente: frontend (PWA)

Frontend de la **intranet de gestión docente** del IES Ramón Arcas Meca, dentro del Proyecto Intermodular del CFGS de Desarrollo de Aplicaciones Web (curso 2026/2027).

Esta es la interfaz de la **Fase 1: Cimientos** de la memoria técnica. Incluye:

- **Pantalla de acceso** conectada al backend (email y contraseña).
- **Panel privado** con el perfil del usuario y accesos a cada sección.
- **Usuarios**: listado y alta de cuentas, según los permisos del usuario.
- **Roles y permisos**: consulta de los roles y de los permisos de cada uno.
- **Diseño adaptado al dispositivo**: menú lateral en escritorio y barra de navegación inferior en móvil.
- **PWA instalable**, con manifiesto y Service Worker.

Los módulos de las fases 2 a 4 (tablón, FEM, guardias...) aparecen en la interfaz como *Pendiente de desarrollo* y todavía no tienen funcionalidad.

## Tecnologías

| Capa | Tecnología |
|---|---|
| Lenguaje | TypeScript 7 |
| Interfaz | React 19 y CSS propio |
| Servidor de desarrollo y build | Vite 8 |
| PWA | `vite-plugin-pwa` (manifiesto y Service Worker) |
| Calidad de código | Oxlint y comprobación de tipos con `tsc` |
| API | Backend FastAPI de la intranet, mediante `fetch` |

## Estructura

```
.
├── public/                      # Iconos de la PWA
├── src/
│   ├── main.tsx                 # Monta React y registra el Service Worker
│   ├── App.tsx                  # Sesión: muestra el login o el panel privado
│   ├── App.css                  # Estilos de las pantallas
│   ├── index.css                # Estilos globales
│   ├── components/
│   │   ├── LoginPage.tsx        # Pantalla de acceso
│   │   └── IntranetShell.tsx    # Panel privado: navegación y secciones
│   ├── lib/api.ts               # Cliente de la API: peticiones, tipos y errores
│   └── pwa/                     # Registro del Service Worker
├── index.html
├── vite.config.ts               # Proxy hacia la API y configuración de la PWA
├── package.json
└── .env.example                 # Plantilla de configuración (copiar a .env)
```

Los ficheros `contenido.txt` describen la finalidad de cada carpeta.

---

## Puesta en marcha en local

Los comandos están escritos para **PowerShell en Windows**. En Linux o macOS se indica la alternativa cuando cambia.

### Requisitos previos

- **Node.js 22.12 o superior**, que ya incluye npm. Compruébalo con `node --version`.
- **Git**, para clonar el repositorio.
- **El backend de la intranet en marcha**, para iniciar sesión (ver el paso 4). Sin él, el frontend arranca, pero solo se ve la pantalla de acceso.

### 1. Clonar el repositorio

Si ya lo clonaste para el backend, no hace falta repetirlo: solo entra en la carpeta del frontend.

```powershell
git clone https://github.com/xander290290/Proyecto_IntermodularDAW2.git
Set-Location Proyecto_IntermodularDAW2/apps/intranet/frontend
```

En Linux o macOS, usa `cd` en lugar de `Set-Location`. El resto de comandos se ejecutan **desde esta carpeta** (`apps/intranet/frontend`), salvo los del backend.

### 2. Instalar las dependencias

```powershell
npm ci
```

Instala las versiones exactas de `package-lock.json`. La carpeta `node_modules/` **no se sube al repositorio**, porque está en `.gitignore`.

### 3. Configurar las variables de entorno

Copia la plantilla:

```powershell
Copy-Item .env.example .env
```

En Linux o macOS: `cp .env.example .env`.

| Variable | Descripción |
|---|---|
| `VITE_API_BASE_URL` | Ruta base de la API. Por defecto, `/api/intranet/v1`. En local no hay que cambiarla. |

Si modificas `.env`, reinicia el servidor de desarrollo o repite el build.

> **Importante:** las variables que empiezan por `VITE_` quedan incluidas en el código que recibe el navegador, así que **no guardes en ellas contraseñas ni claves**. El fichero `.env` no se sube al repositorio: solo se versiona `.env.example`.

### 4. Arrancar el backend

Sigue el [README del backend](../backend/README.md) para levantar MongoDB con Docker, configurar la API y crear el administrador inicial.

Si ya lo tienes instalado y configurado, abre **otra terminal** en `apps/intranet/backend` y, con Docker Desktop abierto, ejecuta:

```powershell
docker compose up -d
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

En Linux o macOS, activa el entorno con `source .venv/bin/activate`.

La API debe quedar disponible en <http://127.0.0.1:8000>. Compruébalo abriendo <http://127.0.0.1:8000/docs>.

### 5. Arrancar el frontend

```powershell
npm run dev
```

Abre <http://localhost:5173>. Si ese puerto está ocupado, Vite usa otro y lo muestra en la terminal.

### 6. Probar que funciona

1. Inicia sesión con el administrador inicial: los valores `INITIAL_ADMIN_EMAIL` e `INITIAL_ADMIN_PASSWORD` del `.env` **del backend**.
2. Comprueba que el panel te saluda y muestra tu email y tu rol.
3. Entra en **Usuarios** y registra una cuenta con el rol `profesor`.
4. Entra en **Roles y permisos** y consulta los permisos de cada rol.
5. Cierra sesión y entra con la cuenta nueva. En **Usuarios** debe aparecer `Permisos insuficientes.`, porque ese rol no puede consultarlos.

---

## Cómo se conecta con el backend

El frontend nunca accede a MongoDB: todo pasa por la API.

```
Navegador  ──►  Vite (localhost:5173)  ──►  FastAPI (127.0.0.1:8000)  ──►  MongoDB
                proxy de /api
```

Vite reenvía al backend las peticiones que empiezan por `/api`. Para el navegador todo está en el mismo origen, por lo que en local no hace falta configurar CORS. Si tu API usa otra dirección o puerto, cambia `server.proxy` en `vite.config.ts`.

**Endpoints que utiliza** (prefijo `/api/intranet/v1`)

| Pantalla | Método y ruta |
|---|---|
| Acceso | `POST /auth/login` y `GET /users/me` |
| Usuarios | `GET /users`, `POST /users/register` y `GET /roles` |
| Roles y permisos | `GET /roles` y `GET /roles/{role_name}/permissions` |
| Cerrar sesión | `POST /auth/logout` |

**Sesión y permisos**

- El access token se guarda **solo en memoria**, no en `localStorage`. Al recargar la página hay que iniciar sesión de nuevo.
- Todavía no se usa `POST /auth/refresh`. Cuando el access token caduca (30 minutos por defecto), hay que volver a entrar.
- Los permisos los comprueba siempre el backend. La interfaz muestra el error que devuelve la API.

## Comandos disponibles

| Comando | Qué hace |
|---|---|
| `npm run dev` | Arranca el servidor de desarrollo con recarga automática. |
| `npm run check` | Comprueba los tipos de TypeScript. |
| `npm run lint` | Analiza el código con Oxlint. |
| `npm run build` | Comprueba los tipos y genera la versión de producción en `dist/`. |
| `npm run preview` | Sirve en local la versión generada en `dist/`. |

Todavía no hay pruebas automatizadas del frontend. Antes de subir cambios, ejecuta `npm run lint` y `npm run build`.

## Versión de producción y PWA

```powershell
npm run build
npm run preview
```

Abre <http://localhost:4173>. `preview` también reenvía `/api` al backend, así que puedes iniciar sesión si la API está en marcha.

El Service Worker **solo se genera con el build**, por lo que la instalación de la PWA se prueba con `preview` y no con `npm run dev`. En Chrome o Edge, usa el icono de instalar de la barra de direcciones.

El Service Worker solo guarda en caché los ficheros estáticos de la aplicación, nunca las respuestas de la API. Sin conexión se abre la interfaz, pero no se puede iniciar sesión ni consultar datos.

`preview` sirve para probar el build, no para producción. Para desplegar la aplicación hay que publicar `dist/` en un servidor web con HTTPS y configurar en él un proxy de `/api` hacia el backend.

## Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `La solicitud a la API falló (HTTP 502)` al iniciar sesión | El backend no está en marcha o no usa el puerto 8000 | Abre <http://127.0.0.1:8000/docs>. Si no carga, arranca el backend (paso 4). |
| `No se pudo conectar con la API...` | El servidor de Vite se ha parado o `VITE_API_BASE_URL` no es correcta | Comprueba la terminal de `npm run dev` y el valor de `.env`. |
| `Correo o contrasena incorrectos.` | Credenciales erróneas o administrador inicial sin crear | Revisa las variables `INITIAL_ADMIN_*` y la solución de problemas del [README del backend](../backend/README.md). |
| `Permisos insuficientes.` | Tu rol no tiene permiso para esa acción | Entra con un usuario `admin`. |
| `No autenticado.` o `Token invalido o expirado.` | La sesión ha caducado o se ha cerrado | Cierra sesión y vuelve a entrar. |
| PowerShell no permite ejecutar `npm` (`npm.ps1`) | Política de ejecución de scripts | Ejecuta `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` en esa terminal. |
| `vite` no se reconoce | Faltan las dependencias | Ejecuta `npm ci`. |
| `preview` no muestra los últimos cambios | `dist/` es de un build anterior | Ejecuta `npm run build` y recarga la página. |

## Más información

- [README del backend](../backend/README.md): instalación de la API, la base de datos y los endpoints.
- [Guía de desarrollo](GUIA-DESARROLLO-Y-BACKEND.md): cómo se creó este frontend y su relación con el backend.

## Licencia

Distribuido bajo licencia **MIT**, igual que el backend. Ver [LICENSE](../backend/LICENSE).
