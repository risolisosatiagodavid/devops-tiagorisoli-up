## v0.13.1 (2026-12-18)

### Fix

- **observability**: expose process RSS memory and peak concurrency for Saturation (#53)

## v0.13.0 (2026-12-18)

### Feat

- **observability**: add in-flight HTTP requests metric for Saturation golden signal

### Fix

- **compose**: remove root init containers and rely on image non-root /data ownership

## v0.12.2 (2026-12-17)

### Refactor

- **schemas**: added null validation to update schema
- optimize database startup and operations
- cleanup duplicated code from logging files

## v0.12.1 (2026-12-17)

### Fix

- add missing validation to patch operation

## v0.12.0 (2026-11-24)

### Feat

- **observability**: migrate from local Grafana stack to Datadog Cloud via OTLP (#46)

## v0.11.0 (2026-10-30)

### Feat

- **main**: add app startup message

### Fix

- **compose**: resolve docker volume permissions issue (#40)

## v0.10.0 (2026-10-21)

### Feat

- add structured JSON request logs correlated with OpenTelemetry traces
- add Prometheus HTTP metrics and a custom Grafana RED dashboard
- add k6 load testing and run it in pull request CI

### CI

- publish and deploy the project-versioned Docker image after changes reach main

## v0.9.0 (2026-10-21)

### Feat

- add k6 for load testing and traffic generation
- **monitoring**: add logs with json logging integration
- add prometheus integration for monitoring

### Fix

- **telemetry**: correct header format for grafana cloud otel exporting (#33)

## v0.8.0 (2026-10-21)

### Feat

- add k6 for load testing and traffic generation
- **monitoring**: add logs with json logging integration
- add prometheus integration for monitoring

### Fix

- **telemetry**: correct header format for grafana cloud otel exporting (#33)
- attempt to fix render deploy hook issue (#30)
- change render deploy command format (#28)

## v0.7.0 (2026-10-16)

### Feat

- **ui**: add inventory and health dashboards with tests

### Fix

- **compose**: repair db volume permissions causing container to not start
- **Dockerfile**: add missing destination for COPY (pyproject.toml) to resolve buildx parse error (#27)

## v0.6.0 (2026-10-14)

### Feat

- add otel support for future integration

### Refactor

- optimize otel implementation and integration

## v0.5.1 (2026-10-09)

### Fix

- **database**: resolve database relative path issue

## v0.5.1 (2026-10-09)

### Fix

- **database**: resolve database relative path issue

## v0.5.0 (2026-10-02)

### Feat

- add sqlite database session logic

### Fix

- **test_api**: solve clean repository feature db integration

### Refactor

- swap in memory data for database persistence
- add database connection to main.py
- add item model to database.py

## v0.4.0 (2026-09-19)

### Feat

- add patch method and tests (#13)

## v0.3.1 (2026-09-15)

### Feat

- add CI pipeline configuration in ci.yml (#9)

### Fix

- missing version field in read root test

## v0.3.0 (2026-09-15)

### Feat

- add compose for production and development

## v0.2.0 (2026-09-15)

### Feat

- add app version (#6)
- add dockerfile and dockerignore (#4)
- Add unit tests for POST, GET, DELETE (#2)
- scaffold initial FastAPI app and inventory endpoints

### Fix

- resolve error in versioning import format (#7)
- resolve empty dockerignore (#5)
- resolve delete functions returning 422 failing tests
