
## Pipeline CI/CD Docker-Centrico

### Arquitectura Híbrida de Runners
El pipeline utiliza dos runners especializados para optimizar rendimiento:

*   **Runner Linux (`ubuntu-ci-runner-jsg`):** Linting y testing nativo
    *   `backend-lint`: Pylint, Flake8, Black, isort
    *   `frontend-lint`: ESLint, Prettier
    *   `backend-test`: Pytest con PostgreSQL + Immudb
    *   `frontend-test`: Jest/Vue Test Utils

*   **Runner Windows (`windows-op-rl`):** Construccion y Docker
    *   `validate`: Validacion de registry Docker
    *   `build-*-image`: Construccion paralela de imagenes
    *   `push`: Publicacion a registry
    *   `package`: Empaquetado offline completo

### Stages del Pipeline
```yaml
stages:
  - validate      # Validacion Docker registry
  - lint          # Analisis estatico (Linux)
  - test          # Testing unitario (Linux)
  - build         # Construccion imagenes (Windows)
  - push          # Publicacion registry (Windows)
  - package       # Empaquetado offline (Windows)
  - deploy        # Despliegue automatico (Windows)
```

### Quality Gates y Calidad SIL1

#### Configuracion de Calidad Centralizada
```yaml
# Variables de Calidad
PYLINT_QUALITY_GATE: "5.0"      # Desarrollo (5.0) → SIL1 (8.5)
PYLINT_ENABLE: "E,R,W"          # Errores + Warnings + Refactor
PYLINT_DISABLE: "C"             # Flexibilidad de estilo
```

#### Niveles de Calidad Implementados
| Nivel | Quality Gate | Severidad | Uso |
|-------|--------------|-----------|-----|
| **Desarrollo** | 5.0 | Errores + Warnings + Refactor | ✅ Actual |
| **Staging** | 7.0 | Errores + Warnings | 🔄 Proximo |
| **SIL1** | 8.5 | Errores + Warnings + Refactor | 🎯 Objetivo |

#### Artefactos de Calidad
* **Backend:** `pylint-report.json`, `flake8-report.txt`, `black-report.txt`, `isort-report.txt`
* **Frontend:** `eslint-report.json`, `prettier-report.txt`
* **Coverage:** `coverage.xml`, `test-results.xml`

### Construccion Docker Paralela
El pipeline construye 7 imagenes en paralelo:

#### Imagenes Custom (Built from Source)
* `rl-dashboard-backend:$VERSION`
* `rl-dashboard-frontend:$VERSION`

#### Imagenes Oficiales (Pulled & Tagged)
* `rl-dashboard-postgres:$VERSION` (postgres:16-alpine)
* `rl-dashboard-adminer:$VERSION` (adminer:latest)
* `rl-dashboard-keycloak:$VERSION` (quay.io/keycloak/keycloak:25.0)
* `rl-dashboard-minio:$VERSION` (minio/minio:latest)
* `rl-dashboard-immudb:$VERSION` (codenotary/immudb:latest)

### Empaquetado Offline Completo
Genera un paquete autocontenido para despliegue sin internet:

```
deploy-package/
├── images/
│   ├── backend-$VERSION_SHORT.tar
│   ├── frontend-$VERSION_SHORT.tar
│   ├── postgres-$VERSION_SHORT.tar
│   ├── adminer-$VERSION_SHORT.tar
│   ├── keycloak-$VERSION_SHORT.tar
│   ├── minio-$VERSION_SHORT.tar
│   └── immudb-$VERSION_SHORT.tar
├── docker-compose.yml
├── .env.template
├── README.md
└── DEPLOY-TOOLS.md
```

## Estandares de Calidad y Seguridad

### Linting y Formato
Este proyecto aplica reglas estrictas de calidad automatica:

#### Backend (Python)
* **Pylint:** Analisis estatico con quality gates
* **Flake8:** Verificacion PEP8 y complejidad
* **Black:** Formato automatico estricto
* **isort:** Organizacion de imports

#### Frontend (JavaScript/TypeScript/Vue)
* **ESLint:** Analisis estatico con configuracion personalizada
* **Prettier:** Formato automatico consistente
* **Zero Warnings Policy:** Sin advertencias en produccion

### Configuracion ESLint Personalizada
El proyecto incluye `frontend/eslint.config.js` con:

* **Soporte Multi-Lenguaje:** JavaScript, TypeScript, Vue Components
* **Reglas SIL1-Ready:** Calidad para certificacion de seguridad
* **Overrides Especificos:** Test files, Vue components, TypeScript
* **Globals Configurados:** Node.js, Browser, ES2022

#### Ejemplo de Reglas Clave
```javascript
// Errores Críticos
'no-debugger': 'error'
'no-unused-vars': 'error'
'no-duplicate-imports': 'error'

// Advertencias
'no-console': 'warn'
'no-bitwise': 'warn'

// Estilo
'quotes': ['error', 'single']
'semi': ['error', 'always']
'indent': ['error', 2]
```

### Seguridad y Certificacion
* **SIL1 Compliance:** Configuracion preparada para certificacion Safety Integrity Level 1
* **Security Scanning:** Bandit (Python), npm audit (Node.js)
* **Dependency Security:** Safety check, semgrep SAST
* **Zero Critical Vulnerabilities:** Politica de seguridad estricta


### Commits y Versionado
* **Conventional Commits:** Obligatorio (`feat:`, `fix:`, `chore:`)
* **Semantic Versioning:** Versionado semantico automatico
* **Change Log:** Generacion automatica de cambios

## Integracion Continua

### Flujo de Trabajo
1. **Development:** Branch `feat/RLKB-*` con calidad 5.0
2. **Integration:** Merge a `main` con calidad 7.0
3. **Production:** Tag de version con calidad 8.5 (SIL1)

### Automatizaciones
* **CI/CD:** Pipeline GitLab completo
* **Quality Gates:** Validacion automatica de calidad
* **Security Scans:** Analisis de vulnerabilidades
* **Docker Builds:** Construccion y publicacion automatica
* **Package Generation:** Empaquetado offline automatico

### Monitoreo y Reportes
* **Coverage Reports:** Cobertura de codigo minima 85%
* **Quality Metrics:** Score de calidad por componente
* **Security Reports:** Reportes de vulnerabilidades
* **Performance Metrics:** Tiempos de construccion y despliegue

## Herramientas de Despliegue Windows

### Proyecto Complementario
Las herramientas de despliegue Windows se desarrollan en proyecto separado:
```
A:\SENSIA\WEB_VISION\RL_DASHBOARD\rl-dashboard-deploy-tools\
```

### Ejecutables Generados
* **deploy.exe:** Asistente de despliegue automatico
* **verify.exe:** Herramienta de verificacion de despliegue
* **uninstall.exe:** Desinstalacion completa

### Scripts PowerShell
* **Deploy-Offline.ps1:** Despliegue manual paso a paso
* **Load-Images.ps1:** Carga de imagenes Docker
* **Verify-Deployment.ps1:** Verificacion de salud
* **Uninstall.ps1:** Limpieza completa

---
**Sensia Solutions - Engineering Department**
*RedLook Architecture Team*
*CI/CD Pipeline v1.0.1 - SIL1 Ready*