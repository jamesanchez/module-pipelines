# Module Pipelines

Repositorio de plantillas modularizadas para pipelines de GitLab CI/CD.

## 🎯 Nueva Funcionalidad: Universal Lint

¡Ahora disponible! **Template de lint universal** que detecta automáticamente el tipo de proyecto y ejecuta los linters apropiados.

### 📋 Características del Universal Lint

- **🔍 Auto-detección** de lenguajes (Python, Node.js, Go, Java, C/C++, Docker, YAML)
- **⚡ Multi-lenguaje** en un solo job
- **🛡️ Seguridad** integrada (Bandit, Safety, Flawfinder, etc.)
- **📊 Reportes** unificados en múltiples formatos
- **🎛️ Configurable** y extensible

### 🚀 Uso Sencillo

```yaml
# En tu .gitlab-ci.yml
include:
  - project: 'devops/module-pipelines'
    file: '/templates/common/universal-lint.yml'

lint:
  extends: .universal-lint
```

### 📁 Templates Disponibles

- **`.universal-lint`** - Auto-detecta y lintea todo
- **`.python-lint`** - Especializado para Python
- **`.nodejs-lint`** - Especializado para Node.js
- **`.go-lint`** - Especializado para Go
- **`.c-cpp-lint`** - 🆕 Especializado para C/C++
- **`.docker-lint`** - Especializado para Docker

### 🔧 Linters para C/C++

El template de C/C++ incluye:

- **🔧 clang-format** - Formato de código estándar
- **🔍 cppcheck** - Análisis estático completo
- **🔒 flawfinder** - Escaneo de seguridad
- **📋 cmake-lint** - Lint para archivos CMakeLists.txt

#### Uso para C/C++:

```yaml
# Auto-detección (recomendado)
lint:
  extends: .universal-lint

# Especializado para C/C++
c-cpp-lint:
  extends: .c-cpp-lint
```

## Arquitectura

```
templates/
├── common/
│   ├── universal-lint.yml              # 🆕 Universal Lint - Auto-detecta lenguajes
│   ├── universal-lint-example.yml      # 🆕 Ejemplos de uso del Universal Lint
│   ├── validate-repo.yml               # Validación de repositorio
│   └── notifications.yml               # Notificaciones
├── apps/
│   ├── python-backend/
│   │   ├── lint.yml          # Linting para backend Python
│   │   ├── test.yml          # Tests para backend Python
│   │   └── docker-build.yml  # Build de imagen Docker (Dockerfile.backend)
│   └── node-frontend/
│       ├── lint.yml          # Linting para frontend Node.js
│       ├── test.yml          # Tests para frontend Node.js
│       └── docker-build.yml  # Build de imagen Docker (Dockerfile.frontend + Patch vue-tsc)
├── infra/
│   ├── docker/
│   │   ├── scan-trivy.yml     # Escaneo de seguridad genérico para cualquier imagen
│   │   ├── container-scan.yml # Escaneo de seguridad con exit codes (HIGH,CRITICAL)
│   │   └── registry-push.yml  # Lógica de login/push a registry
│   └── winrm-deploy/
│       ├── remote-win.yml           # Deploy remoto a Windows via WinRM
│       ├── remote-deploy-enhanced.yml # Deploy remoto avanzado con Python
│       ├── offline-pkg.yml          # Creación de paquete offline completo
│       └── create-package-zip.yml   # Creación de paquete de repositorio completo
└── common/
    ├── validate-repo.yml      # Validación de repositorio
    ├── consolidated-reports.yml # Reportes consolidados con HTML
    └── notifications.yml      # Notificaciones comunes
```

## Uso

### Para proyectos Python + Node.js

1. Incluir las plantillas necesarias en tu `.gitlab-ci.yml`:

```yaml
include:
  - local: 'templates/common/validate-repo.yml'
  - local: 'templates/apps/python-backend/lint.yml'
  - local: 'templates/apps/python-backend/test.yml'
  - local: 'templates/apps/python-backend/docker-build.yml'
  - local: 'templates/apps/node-frontend/lint.yml'
  - local: 'templates/apps/node-frontend/test.yml'
  - local: 'templates/apps/node-frontend/docker-build.yml'
  - local: 'templates/infra/docker/container-scan.yml'
  - local: 'templates/infra/docker/registry-push.yml'
  - local: 'templates/common/consolidated-reports.yml'
  - local: 'templates/infra/winrm-deploy/offline-pkg.yml'
  - local: 'templates/infra/winrm-deploy/create-package-zip.yml'
  - local: 'templates/infra/winrm-deploy/remote-deploy-enhanced.yml'
  - local: 'templates/common/notifications.yml'
```

2. Configurar las variables necesarias en tu proyecto:
   - `DOCKER_REGISTRY`: URL del registry Docker
   - `DOCKER_NAMESPACE`: Namespace para las imágenes
   - `CI_REGISTRY_USER`: Usuario del registry
   - `CI_REGISTRY_PASSWORD`: Password del registry

### Variables de Configuración

#### Python Backend
- `PYLINT_QUALITY_GATE`: Umbral mínimo de score (default: 5.0)
- `PYLINT_ENABLE`: Severidades habilitadas (default: "E,R,W")
- `PYLINT_DISABLE`: Severidades deshabilitadas (default: "C")

#### Node.js Frontend
- `NODE_VERSION`: Versión de Node.js (default: "18")

#### Seguridad
- `SLACK_WEBHOOK`: Webhook para notificaciones a Slack (opcional)

#### Deploy
- `DEPLOY_MODE`: Modo de deploy ("ci", "staging", "production", "on-demand")
- `DEPLOY_TYPE`: Tipo de deploy ("offline", "package", "remote")
- `WIN_SERVER_HOST`: Host del servidor Windows para deploy
- `WIN_SERVER_USERNAME`: Usuario para conexión WinRM
- `WIN_SERVER_PASSWORD`: Password para conexión WinRM
- `WINRM_PORT`: Puerto WinRM (default: "5986")

## Plantillas Disponibles

### Apps

#### Python Backend
- **lint.yml**: Ejecuta pylint, flake8, black, isort
- **test.yml**: Ejecuta pytest con PostgreSQL e immudb
- **docker-build.yml**: Construye imagen Docker del backend

#### Node Frontend
- **lint.yml**: Ejecuta ESLint y Prettier
- **test.yml**: Ejecuta tests con Vitest/Jest
- **docker-build.yml**: Construye imagen Docker del frontend (con patch vue-tsc)

### Infraestructura

#### Docker
- **scan-trivy.yml**: Escaneo de seguridad con Trivy (básico)
- **container-scan.yml**: Escaneo de seguridad con Trivy (exit codes HIGH,CRITICAL)
- **registry-push.yml**: Push de imágenes a registry Docker

#### WinRM Deploy
- **remote-win.yml**: Deploy remoto básico a servidores Windows
- **remote-deploy-enhanced.yml**: Deploy remoto avanzado con Python y manejo de errores
- **offline-pkg.yml**: Creación de paquete offline completo
- **create-package-zip.yml**: Creación de paquete de repositorio completo

### Comunes

- **validate-repo.yml**: Validación de repositorio y entorno Docker
- **consolidated-reports.yml**: Reportes consolidados con HTML y métricas
- **notifications.yml**: Notificaciones de éxito/fracaso y Slack

## Ejemplos de Uso

### Pipeline Básico (CI)
```yaml
include:
  - local: 'templates/common/validate-repo.yml'
  - local: 'templates/apps/python-backend/lint.yml'
  - local: 'templates/apps/python-backend/test.yml'
  - local: 'templates/apps/node-frontend/lint.yml'
  - local: 'templates/apps/node-frontend/test.yml'
  - local: 'templates/common/consolidated-reports.yml'
  - local: 'templates/common/notifications.yml'

variables:
  DEPLOY_MODE: "ci"
```

### Pipeline Completo (Deploy)
```yaml
include:
  - local: 'templates/common/validate-repo.yml'
  - local: 'templates/apps/python-backend/lint.yml'
  - local: 'templates/apps/python-backend/test.yml'
  - local: 'templates/apps/python-backend/docker-build.yml'
  - local: 'templates/apps/node-frontend/lint.yml'
  - local: 'templates/apps/node-frontend/test.yml'
  - local: 'templates/apps/node-frontend/docker-build.yml'
  - local: 'templates/infra/docker/container-scan.yml'
  - local: 'templates/infra/docker/registry-push.yml'
  - local: 'templates/common/consolidated-reports.yml'
  - local: 'templates/infra/winrm-deploy/create-package-zip.yml'
  - local: 'templates/common/notifications.yml'

variables:
  DEPLOY_MODE: "on-demand"
  DEPLOY_TYPE: "package"
```

### Pipeline Deploy Remoto
```yaml
include:
  - local: 'templates/common/validate-repo.yml'
  - local: 'templates/apps/python-backend/docker-build.yml'
  - local: 'templates/apps/node-frontend/docker-build.yml'
  - local: 'templates/infra/docker/registry-push.yml'
  - local: 'templates/infra/winrm-deploy/remote-deploy-enhanced.yml'
  - local: 'templates/common/notifications.yml'

variables:
  DEPLOY_MODE: "on-demand"
  DEPLOY_TYPE: "remote"
  WINRM_HOST: "192.168.1.100"
  WINRM_USER: "administrator"
  WINRM_PASSWORD: "$WINDOWS_PASSWORD"
```

## Ejemplo Completo

Ver `templates/rl-dashboard-test.yml` para un ejemplo completo de implementación.

## Contribuciones

1. Crear nuevas plantillas en la estructura apropiada
2. Seguir las convenciones de nomenclatura
3. Documentar variables requeridas
4. Probar con proyectos reales antes de mergear
