# 🚀 Pipeline Completo: rl-dashboard-full-pipeline

## 📋 Descripción General

Pipeline completo para proyectos multi-stack (Python + Node.js + Docker) con CI/CD automatizado y múltiples opciones de deployment.

---

## 🎮 **Ejecución Manual (On-Demand)**

### 🔧 **Configuración en GitLab UI**

1. **Ve a tu proyecto** → **CI/CD** → **Pipelines**
2. **Click en "Run pipeline"**
3. **Configura los siguientes parámetros:**

#### **📝 Variables Obligatorias:**

| Variable | Valor | Descripción |
|----------|-------|-------------|
| **Branch** | `main` | **Solo se puede ejecutar desde main** |
| `DEPLOY_MODE` | `on-demand` | Modo de ejecución manual |
| `DEPLOY_TYPE` | Ver opciones abajo | Tipo de deployment |

---

## 🎯 **Escenarios de Deployment**

### 📦 **OFFLINE_INSTALLER**

**🎯 Uso:** Crear instalador Windows offline con todos los Docker images

**⚙️ Variables:**
```yaml
DEPLOY_MODE: "on-demand"
DEPLOY_TYPE: "OFFLINE_INSTALLER"
```

**🔄 Jobs que se ejecutan:**
1. ✅ `build-backend-image` - Build imagen backend
2. ✅ `build-frontend-image` - Build imagen frontend
3. ✅ `build-postgres-image` - Build imagen PostgreSQL
4. ✅ `build-adminer-image` - Build imagen Adminer
5. ✅ `build-keycloak-image` - Build imagen Keycloak
6. ✅ `build-minio-image` - Build imagen MinIO
7. ✅ `build-immudb-image` - Build imagen Immudb
8. ✅ `create-images-manifest` - Crear manifiesto de imágenes
9. ✅ `push-docker-images` - Subir imágenes al registry
10. ✅ `save-complete-docker-artifacts` - Guardar artifacts Docker
11. ✅ `build_windows_offline_installer` - Crear instalador Windows (placeholder)

**📦 Artifacts generados:**
- `dist/docker-images-manifest.yml` - Manifiesto de versiones
- `dist/docker-artifacts/*.tar.gz` - Docker images comprimidos
- `dist/offline-installer-placeholder.txt` - Placeholder del instalador

---

### 🌐 **REMOTE_DEPLOY**

**🎯 Uso:** Despliegue remoto a servidores de producción

**⚙️ Variables:**
```yaml
DEPLOY_MODE: "on-demand"
DEPLOY_TYPE: "REMOTE_DEPLOY"
```

**🔄 Jobs que se ejecutan:**
1. ✅ `remote-deploy-placeholder` - Deploy remoto (placeholder)

**📦 Artifacts generados:**
- `dist/remote-deploy-placeholder.txt` - Placeholder del deploy

**🔧 Variables adicionales (futuro):**
```yaml
REMOTE_HOST: "servidor-produccion.com"
REMOTE_USER: "deploy"
REMOTE_KEY: "$SSH_PRIVATE_KEY"
```

---

### 💻 **ONLINE_INSTALLER**

**🎯 Uso:** Crear instalador Windows online que descarga componentes

**⚙️ Variables:**
```yaml
DEPLOY_MODE: "on-demand"
DEPLOY_TYPE: "ONLINE_INSTALLER"
```

**🔄 Jobs que se ejecutan:**
1. ✅ `build_windows_online_installer` - Crear instalador online

**📦 Artifacts generados:**
- `dist/*.exe` - Instalador Windows ejecutable

**🔧 Proceso del job:**
1. Clona `module-pipelines` para obtener scripts
2. Copia repositorio (excluyendo .git, node_modules, etc.)
3. Ejecuta Inno Setup para crear instalador
4. Genera `.exe` con versión del commit

---

## 🔄 **Ejecución Automática (CI)**

### 📥 **Push a Branches (Excepto Main)**

**🎯 Uso:** Validación automática de código en desarrollo

**⚙️ Variables:** No requiere (automático)

**🔄 Jobs que se ejecutan:**
1. ✅ `validate` - Validar entorno Docker
2. ✅ `backend-lint` - Linting Python (Pylint ≥5.0)
3. ✅ `frontend-lint` - Linting Node.js (ESLint)
4. ✅ `backend-test` - Tests Python (Coverage ≥80%)
5. ✅ `frontend-test` - Tests Node.js (Coverage)
6. ✅ `consolidated-reports` - Reportes consolidados

**📦 Artifacts generados:**
- `backend/htmlcov/` - Reporte coverage backend
- `frontend/coverage/` - Reporte coverage frontend
- `reports/quality-report.md` - Reporte consolidado

---

### 🔒 **Merge Requests**

**🎯 Uso:** Validación con bloqueo automático de merge si falla

**⚙️ Variables:** No requiere (automático)

**🔄 Jobs que se ejecutan:**
1. ✅ `validate` - Validar entorno Docker
2. ✅ `backend-lint` - Linting Python (Pylint ≥5.0)
3. ✅ `frontend-lint` - Linting Node.js (ESLint)
3. ✅ `backend-test` - Tests Python (Coverage ≥80%)
4. ✅ `frontend-test` - Tests Node.js (Coverage)
5. ✅ `consolidated-reports` - Reportes consolidados

**🚫 Bloqueo de Merge:**
- **Si falla cualquier job** → Merge bloqueado
- **Quality Gates:** Pylint ≥5.0, Coverage ≥80%
- **Rules:** Mismas que push (consistencia)

---

## 🔧 **Variables de Entorno**

### 🏗️ **Variables Globales (Pre-configuradas)**

```yaml
# Docker Registry
DOCKER_REGISTRY: "articuno:5000"
DOCKER_NAMESPACE: "rl-dashboard"

# Versiones
VERSION: "$CI_COMMIT_SHA"
VERSION_SHORT: "$CI_COMMIT_SHORT_SHA"

# Calidad
PYLINT_QUALITY_GATE: "5.0"
PYLINT_ENABLE: "E,R,W"
PYLINT_DISABLE: "C"
```

### 🎯 **Variables de Control**

| Variable | Valores Posibles | Default | Descripción |
|----------|------------------|---------|-------------|
| `DEPLOY_MODE` | `ci`, `on-demand` | `ci` | Modo de ejecución |
| `DEPLOY_TYPE` | `OFFLINE_INSTALLER`, `REMOTE_DEPLOY`, `ONLINE_INSTALLER` | `OFFLINE_INSTALLER` | Tipo de deployment |

---

## 🚀 **Comandos de Ejecución**

### 🖥️ **Desde GitLab UI (Recomendado)**

1. **Run Pipeline** → **Branch: main**
2. **Variables:**
   ```yaml
   DEPLOY_MODE: "on-demand"
   DEPLOY_TYPE: "OFFLINE_INSTALLER"  # o REMOTE_DEPLOY, ONLINE_INSTALLER
   ```

### 📱 **Desde CLI (Git Push con Variables)**

```bash
# Para ejecutar deployment manual
git push -o ci.variable="DEPLOY_MODE=on-demand" -o ci.variable="DEPLOY_TYPE=OFFLINE_INSTALLER"

# Para ejecutar solo installer online
git push -o ci.variable="DEPLOY_MODE=on-demand" -o ci.variable="DEPLOY_TYPE=ONLINE_INSTALLER"

# Para ejecutar deploy remoto
git push -o ci.variable="DEPLOY_MODE=on-demand" -o ci.variable="DEPLOY_TYPE=REMOTE_DEPLOY"
```

### 🌐 **Usando API de GitLab**

```bash
curl --request POST \
  --form "token=YOUR_CI_TOKEN" \
  --form "ref=main" \
  --form "variables[DEPLOY_MODE]=on-demand" \
  --form "variables[DEPLOY_TYPE]=OFFLINE_INSTALLER" \
  "https://gitlab.com/api/v4/projects/PROJECT_ID/trigger/pipeline"
```

---

## 📊 **Matriz de Ejecución Completa**

| Escenario | Trigger | Branch | DEPLOY_MODE | DEPLOY_TYPE | CI_PIPELINE_SOURCE | CI_OPEN_MERGE_REQUESTS | Jobs que se ejecutan | Tipo |
|-----------|---------|--------|-------------|-------------|-------------------|----------------------|---------------------|-------|
| **Push CI Automático** | Push | feature/*, development* | `ci` (default) | N/A | `push` | `false` | validate → lint → test → report | Automático |
| **Merge Request** | MR | any | `ci` (default) | N/A | `merge_request_event` | N/A | validate → lint → test → report (bloquea merge) | Automático |
| **Desarrollo Temporal** | Cualquiera | development | N/A | N/A | Cualquiera | N/A | Todos los jobs disponibles (para pruebas) | Manual |
| **Offline Installer** | Manual | main | `on-demand` | `OFFLINE_INSTALLER` | `web` | N/A | Pipeline completo: build → push → manifest → package → deploy | Manual |
| **Remote Deploy** | Manual | main | `on-demand` | `REMOTE_DEPLOY` | `web` | N/A | CI + remote-deploy-placeholder | Manual |
| **Online Installer** | Manual | main | `on-demand` | `ONLINE_INSTALLER` | `web` | N/A | CI + build_windows_online_installer | Manual |

### 🎯 **Notas Importantes:**
- **development***: Branch temporal para pruebas sin restricciones
- **Prioridad**: MR tiene prioridad sobre push (evita pipelines duplicados)
- **On-demand**: Solo se ejecuta desde `main` con variables específicas
- **Jobs manuales**: Requieren clic manual en GitLab UI para ejecutarse

---

## 📊 **Matriz de Ejecución (Resumen Simplificado)**

| Escenario | Trigger | Branch | DEPLOY_MODE | DEPLOY_TYPE | Jobs |
|-----------|---------|--------|-------------|-------------|------|
| **CI Automático** | Push | feature/* | `ci` (default) | N/A | validate, lint, test, report |
| **Merge Request** | MR | any | `ci` (default) | N/A | validate, lint, test, report (bloquea merge) |
| **Offline Installer** | Manual | main | `on-demand` | `OFFLINE_INSTALLER` | Build + Push + Package + Installer |
| **Remote Deploy** | Manual | main | `on-demand` | `REMOTE_DEPLOY` | Remote deploy placeholder |
| **Online Installer** | Manual | main | `on-demand` | `ONLINE_INSTALLER` | Windows online installer |

---

## ⚠️ **Consideraciones Importantes**

### 🔒 **Seguridad**
- **On-demand solo desde main** - Protección de producción
- **Jobs manuales** - Previenen ejecuciones accidentales
- **Quality gates estrictos** - Pylint ≥5.0, Coverage ≥80%

### 🚀 **Performance**
- **CI en paralelo** - Lint y tests ejecutan simultáneamente
- **Cache inteligente** - pip y node_modules cacheados
- **Docker layer caching** - Optimización de builds

### 📦 **Artifacts**
- **Expiración:** 1 semana (configurable)
- **Cleanup automático** - Limpieza de artifacts antiguos
- **Size optimization** - Solo archivos necesarios

---

## 🛠️ **Troubleshooting**

### ❌ **Pipeline no se ejecuta**
- **Verifica:** Branch debe ser `main` para on-demand
- **Verifica:** Variables `DEPLOY_MODE` y `DEPLOY_TYPE` correctas

### ❌ **Job falla en build**
- **Verifica:** Dockerfiles existen en rutas correctas
- **Verifica:** Registry credentials configurados

### ❌ **Tests fallan**
- **Verifica:** Coverage ≥80% requerido
- **Verifica:** Pylint score ≥5.0 requerido

### ❌ **Installer falla**
- **Verifica:** Inno Setup instalado en runner Windows
- **Verifica:** Scripts de installer.iss accesibles

---

## 📞 **Soporte**

- **Autor:** DevSecOps. Jaime I. Sanchez G.
- **Última actualización:** Enero 2026
- **Repositorio:** `devops/module-pipelines`
- **Template:** `templates/complete/rl-dashboard-full-pipeline.yml`

**🚀 Para cualquier duda o mejora, contactar al equipo DevSecOps.**
