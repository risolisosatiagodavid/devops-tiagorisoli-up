# Inventory Management API

[![CI](https://github.com/risolisosatiagodavid/devops-tiagorisoli-up/actions/workflows/ci.yml/badge.svg)](https://github.com/risolisosatiagodavid/devops-tiagorisoli-up/actions/workflows/ci.yml)
[![CD](https://github.com/risolisosatiagodavid/devops-tiagorisoli-up/actions/workflows/cd.yml/badge.svg?branch=main)](https://github.com/risolisosatiagodavid/devops-tiagorisoli-up/actions/workflows/cd.yml)
![Release](https://img.shields.io/github/v/release/risolisosatiagodavid/devops-tiagorisoli-up)
[![Live Demo](https://img.shields.io/badge/Demo-Render-46E3B7?logo=render&logoColor=white)](https://inventoryapi-api.onrender.com)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Distroless-2496ED?logo=docker&logoColor=white)
[![Docker Hub](https://img.shields.io/docker/v/tiagorisoli/inventoryapi-api?label=docker%20hub&logo=docker&logoColor=white&color=2496ED)](https://hub.docker.com/r/tiagorisoli/inventoryapi-api)

API REST construida con FastAPI para la gestión de inventario, desarrollada en el marco del Trabajo Práctico de la materia DevOps.

El objetivo central del proyecto es servir como caso de estudio práctico para implementar un ciclo de vida de desarrollo de software moderno y seguro (SDLC): arquitectura de empaquetado multi-stage, aislamiento reproducible de entornos con `uv`, automatización de pruebas unitarias y cobertura, versionado semántico formal y pipelines de CI/CD con GitHub Actions.

---

## Stack Tecnológico

* **Lenguaje y Framework:** Python 3.11+, FastAPI, Pydantic v2.
* **Base de Datos:** `SQLite`/`SQLAlchemy`
* **Gestor de Entorno y Paquetes:** `uv` (resolución determinística basada en `uv.lock`).
* **Testing & Calidad:** `pytest`, `pytest-cov`, `httpx`, `k6` (via docker compose).
* **Versionado y Changelog:** Commitizen (`cz_conventional_commits`, SemVer 2.0).
* **Contenedores:** `Docker`, `Docker Compose`, `Multi-stage builds`, `Google Distroless`.
* **CI/CD:** GitHub Actions (Validación de PRs y Releases automatizados).
* **Observabilidad:** `OpenTelemetry` y `Datadog Cloud`.
* **Deploy:** `Render`.

---

## Diagrama de la Arquitectura
---
```mermaid
flowchart TD
    subgraph dev["1. Development"]
        Code[Write code] --> Push[Push to Feature Branch] --> OPR[Open Pull Request]
    end

    subgraph ci["2. Continuous Integration (ci.yml)"]
        QC[Quality & Commitizen] --> Unit[Unit Tests + Coverage] --> Load[k6 Load Test]
    end

    subgraph cd["3. Continuous Deployment (cd.yml)"]
        CITests[Run Tests on main] --> Release[Release & SemVer Tag] --> Build[Build & Push Docker Hub] --> Deploy[Deploy to Render]
    end

    OPR --> QC
    Load -->|All checks pass| Merge[Merge PR to main]
    Load -->|Any check fails| BlockCI[Job Failed - Merge Blocked]
    Merge --> CITests
    CITests -->|Test fails| BlockCD[Release Blocked]

    classDef fail fill:#3d1a1a,stroke:#e05252,color:#fff
    classDef ok fill:#1a3d2b,stroke:#3fb950,color:#fff
    class BlockCI,BlockCD fail
    class Deploy ok
```
---
## Decisiones de Arquitectura: Docker Multi-Stage y Google Distroless

La imagen de contenedor se organiza en un `Dockerfile` multi-stage con dos targets específicos para desacoplar el entorno de desarrollo del de producción:

### Target `development`
* Utiliza una imagen base de Python completa (`python:3.11-slim`).
* Incluye herramientas de testing, depuración y utilidades de shell.
* Soporta hot-reload (`--reload`) sincronizado con el host mediante bind mounts en `compose.yaml` (`./app:/app/app` y `./pyproject.toml:/app/pyproject.toml:ro`).

### Target `production` y Justificación de Google Distroless
Para la imagen final de despliegue se utiliza `gcr.io/distroless/python3-debian12`:

1. **Reducción radical de la superficie de ataque:** Las imágenes Distroless contienen estrictamente el runtime de Python y sus librerías compartidas mínimas. No incluyen shell (`/bin/sh`, `/bin/bash`), administradores de paquetes (`apt`, `dpkg`) ni binarios estándar del sistema operativo (`curl`, `wget`, `nc`).
2. **Mitigación de RCE (Remote Code Execution):** En caso de una vulnerabilidad de ejecución remota de código en la aplicación o sus dependencias, un atacante no puede invocar shells secundarios, ejecutar scripts maliciosos ni descargar binarios de post-explotación.
3. **Escaneo de Vulnerabilidades (CVEs):** Al eliminar paquetes y utilidades accesorias del sistema operativo base, se reduce drásticamente el ruido de falsos positivos y la presencia de vulnerabilidades críticas o altas en análisis estáticos de contenedores (Trivy, Grype).
4. **Principio de Mínimo Privilegio e Inmutabilidad:** La aplicación se ejecuta bajo un usuario sin privilegios (`nonroot`).

---

## Endpoints de la API

La aplicación sirve el panel web en `/` y expone operaciones RESTful estándar sobre el recurso `/items`.

| Método | Endpoint | Descripción | Códigos de Respuesta |
|---|---|---|---|
| `GET` | `/` | Panel web de gestión del inventario | `200 OK` |
| `GET` | `/health` | Página visual con el estado del servicio | `200 OK` |
| `GET` | `/healthz` | Healthcheck JSON para monitoreo y automatizaciones | `200 OK` |
| `GET` | `/items` | Lista la totalidad del inventario registrado | `200 OK` |
| `GET` | `/items/{item_id}` | Obtiene el detalle de un ítem por ID | `200 OK`, `404 Not Found` |
| `POST` | `/items` | Crea un nuevo ítem en el inventario | `201 Created` |
| `PATCH` | `/items/{item_id}` | Actualización parcial de campos de un ítem | `200 OK`, `400 Bad Request`, `404 Not Found` |
| `DELETE` | `/items/{item_id}` | Remueve un ítem del inventario | `204 No Content`, `404 Not Found` |

### Esquema de Datos (`Item`)

```json
{
  "name": "string",
  "price": 0.0,
  "quantity": 0.0
}
```

---

## Versionado Semántico y Conventional Commits

El proyecto implementa **Semantic Versioning (SemVer)** automatizado mediante **Commitizen**. 

* La versión oficial del proyecto se gestiona como fuente única de verdad en la clave `project.version` de `pyproject.toml`.
* En runtime, el endpoint `/healthz` resuelve la versión instalada mediante `tomllib` de forma nativa sin acoplamientos estáticos.
* Los mensajes de commit deben respetar la especificación de **Conventional Commits**:
  * `fix:` incrementa el segmento **PATCH** (`0.1.0` -> `0.1.1`).
  * `feat:` incrementa el segmento **MINOR** (`0.1.0` -> `0.2.0`).
  * `feat!:` o `BREAKING CHANGE:` incrementa el segmento **MAJOR** (`0.1.0` -> `1.0.0`).
  * `docs:`, `ci:` y `test:` no incrementan la versión de la API por sí solos.

  Al integrar cambios en `main`, el workflow de CD, mediante un bot de release parsea el historial de commits mediante commitizen, crea el release con tag SemVer, publica `docker.io/tiagorisoli/inventoryapi-api:<project.version>` y solicita a Render desplegar esa imagen mediante el webhook. `production` y `latest` no se usan como referencias de despliegue.

---

## Pipelines de CI/CD (GitHub Actions)

El ciclo de integración y entrega continua se desacopla en dos flujos independientes según el evento:

   **Integración Continua (`ci.yml`):**
   * Se ejecuta ante cada `pull_request` contra la rama `main`.
   * Descarga el historial completo para validar los commits del PR (`cz check`).
   * Ejecuta la suite con cobertura, levanta la API mediante Compose y corre k6 con umbrales de latencia y errores.

   **Entrega Continua (`cd.yml`):**
   * Se ejecuta al hacer push a `main` (por ejemplo, al integrar un PR), corre los tests y publica la imagen usando `project.version`.
   * Utiliza un bot para leer el historial de commits y crear el release con tag SemVer.
   * Invoca el Deploy Hook de Render pasando la misma etiqueta de imagen publicada.


---

## Prerrequisitos

* Python 3.11+
* [`uv`](https://github.com/astral-sh/uv) (gestor de paquetes y entornos virtuales)
* Docker y Docker Compose v2+

---

## Ejecución Local


Para levantar el entorno completo de desarrollo con recarga en caliente sin instalar dependencias en el host:

```bash
docker compose up

# O en segundo plano
docker compose up -d
```

#### Generar tráfico de carga con k6

Con la API iniciada en Docker Compose, ejecuta la prueba acotada con:

```bash
docker compose --profile load-test run --rm k6
```

k6 consulta `/items` y genera un 404 esperado en una de cada cinco iteraciones. El escenario dura unos 50 segundos con hasta 3 usuarios virtuales, valida los códigos HTTP y exige p95 menor a 500 ms. Los errores 404 son parte intencional del tráfico y se consideran respuestas esperadas para k6. Para apuntar a otra URL, se define `K6_BASE_URL`; por defecto, dentro de Compose apunta a `http://api:8000`.

El workflow de CI también levanta la imagen de producción con `docker compose -f compose.prod.yaml up --build --wait --wait-timeout 90 api`; Compose usa el healthcheck de `/healthz` para esperar a que esté lista y después corre el mismo escenario de k6 en cada pull request hacia `main`. Si k6 falla sus checks o umbrales, el job de CI falla; al finalizar, el workflow elimina sus contenedores y volúmenes efímeros.

#### Observabilidad con OpenTelemetry (OTLP) y Datadog Cloud

La API emite un log JSON por request en stdout con `timestamp`, `level`, `path` y `status_code` (además de método, duración, `trace_id` y `span_id`). El access log de Uvicorn está desactivado para evitar líneas duplicadas sin estructura. La instrumentación SQLAlchemy requiere SQLAlchemy 2.0.x; la dependencia está acotada a esa versión para que OpenTelemetry también produzca spans de base de datos.

La aplicación está instrumentada con **OpenTelemetry estándar** (agnóstico al backend) y exporta **trazas**, **métricas HTTP RED** (`inventory.http.requests` e `inventory.http.request.duration`) y **logs correlacionados** por OTLP HTTP/protobuf cuando se define `OTEL_EXPORTER_OTLP_ENDPOINT` (o sus variantes por señal). Si no se define ningún endpoint OTLP, la API sigue generando `trace_id`/`span_id` localmente en los logs JSON sin realizar llamadas de red.

Toda la configuración específica de **Datadog Cloud** (override de Docker Compose, plantilla `.env.example`, dashboard RED, monitores y guía de setup para local y Render) está aislada en [observability/datadog/](./observability/datadog/README.md).

Para levantar el entorno de producción:

```bash
docker compose -f compose.prod.yaml up
```

---

## Ejecución de Tests y Cobertura

La suite de pruebas valida contratos HTTP, persistencia SQLite y manejo de excepciones mediante el cliente de Starlette/FastAPI:

```bash
# Ejecución estándar de tests
uv run pytest -v

# Ejecución con reporte de cobertura detallado
uv run pytest -v --cov=app --cov-report=term-missing
```

La aplicación acepta `DATABASE_URL` para configurar SQLite. Si no se define, usa `inventory.db` en la raíz del proyecto; Docker Compose configura `/data/inventory.db` en su volumen persistente y CI usa una base temporal aislada.
