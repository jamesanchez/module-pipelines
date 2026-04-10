# Jira Management Scripts - Share Library

## 📁 **Descripción**

Este directorio contiene los scripts esenciales para la gestión automática de tickets de Jira en los pipelines de CI/CD de SENSIA.

## 🚀 **Scripts Principales**

### **1. jira_pipeline_workflow.py**
Script principal para la integración con Jira en los pipelines.

**Funcionalidades:**
- ✅ Extracción automática de tickets desde commits SENSIA Flow
- ✅ Validación de estados antes de ejecutar pipeline
- ✅ Avance automático: TO DO → EN CURSO (commits)
- ✅ Integración completa: cualquier estado → FINALIZADA (merges)
- ✅ Comentarios automáticos descriptivos
- ✅ Manejo de errores y estados bloqueados

**Uso:**
```bash
# Para commits (push)
python jira_pipeline_workflow.py commit "feat(api): add endpoints [RLKB-1234]"

# Para merges (integración)
python jira_pipeline_workflow.py merge "feat(api): add endpoints [RLKB-1234]"

# Con acción manual (opcional)
python jira_pipeline_workflow.py commit "feat(api): add endpoints [RLKB-1234]" progress
```

### **2. jira_tickets.py**
Script para listar todos los tickets asignados al usuario.

**Funcionalidades:**
- ✅ Listar tickets de todos los proyectos
- ✅ Mostrar información detallada (estado, prioridad, asignado, etc.)
- ✅ Formato legible con emojis y estructura

**Uso:**
```bash
python jira_tickets.py
```

### **3. ticket_details.py**
Script para ver detalles específicos de un ticket.

**Funcionalidades:**
- ✅ Información completa del ticket
- ✅ Comentarios recientes
- ✅ Fechas, asignados, componentes, etc.

**Uso:**
```bash
python ticket_details.py RLKB-1234
```

### **4. create_test_ticket_simple.py**
Script para crear tickets de prueba bajo el epic RLKB-5399.

**Funcionalidades:**
- ✅ Crear tickets de prueba automáticamente
- ✅ Asignar al usuario actual
- ✅ Descripción predefinida para pruebas

**Uso:**
```bash
python create_test_ticket_simple.py
```

### **5. get_transitions.py**
Script para ver las transiciones disponibles de un ticket.

**Funcionalidades:**
- ✅ Mostrar todas las transiciones posibles
- ✅ IDs y nombres de transiciones
- ✅ Estados destino

**Uso:**
```bash
python get_transitions.py RLKB-1234
```

## **Configuración con Variables de Entorno**

### **Archivo .env (Recomendado)**
Para mayor seguridad, los scripts ahora usan variables de entorno desde un archivo `.env`:

1. **Crear archivo `.env`:**
```bash
# Copiar el template
cp .env.example .env

# Editar con tus credenciales
JIRA_TOKEN=ATATT3xFfGF0x2Szg18W62vCyvq8BuIrZlZbOrFb_YOUR_TOKEN
JIRA_DOMAIN=redlook.atlassian.net
JIRA_EMAIL=jsanchez@sensia-solutions.com
USER_ACCOUNT_ID=712020:27dc25b1-e15a-428e-9860-74138abe1640
```

2. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

### **Variables de Entorno Disponibles**
- `JIRA_TOKEN`: Token de API de Atlassian
- `JIRA_DOMAIN`: Dominio de Jira (redlook.atlassian.net)
- `JIRA_EMAIL`: Email del usuario
- `USER_ACCOUNT_ID`: ID de cuenta para asignación de tickets

### **Configuración Legacy (Código Directo)**
Los scripts también funcionan con configuración directa en el código (no recomendado para producción):

```python
JIRA_TOKEN = "tu_token_de_api"
JIRA_DOMAIN = "redlook.atlassian.net"
JIRA_EMAIL = "tu.email@sensia-solutions.com"
```

## **Workflow de Estados**

### **Comportamiento Automático**
```
COMMITS (PUSH):
├── TO DO → EN CURSO (automático)
└── EN CURSO → sin cambios (se mantiene)

MERGES (INTEGRACIÓN):
└── Cualquier estado activo → FINALIZADA (automático)
    ├── EN CURSO → TRABAJO TERMINADO → MEZCLADO Y PREPARADO → EN PRUEBAS → FINALIZADA
    ├── TRABAJO TERMINADO → MEZCLADO Y PREPARADO → EN PRUEBAS → FINALIZADA
    ├── MEZCLADO Y PREPARADO → EN PRUEBAS → FINALIZADA
    └── EN PRUEBAS → FINALIZADA
```

### **Estados Permitidos**
- ✅ `1 - TO DO` - Avanza automáticamente a EN CURSO
- ✅ `2 - EN CURSO` - Se mantiene durante desarrollo
- ✅ `3 - EN REVISION` - Permite revisión
- ✅ `4 - EN TEST` - Permite testing
- ✅ `5 - EN PRUEBAS` - Permite pruebas finales
- ✅ `4 - MEZCLADO Y PREPARADO` - Estado post-merge
- ✅ `0 - ON HOLD` - Pausado temporalmente

### **Estados Bloqueados**
- ❌ `6 - FINALIZADA` - Detiene pipeline
- ❌ `6 - NO PROCEDE` - Detiene pipeline
- ❌ `0 - NO DEFINIDA` - Detiene pipeline

## 🎯 **Formato de Commits (SENSIA Flow)**

```bash
# Formato obligatorio
tipo(scope): descripción [RLKB-XXXX]

# Ejemplos válidos
feat(auth): implement oauth2 authentication [RLKB-1234]
fix(api): resolve null response in user endpoint [RLKB-5678]
refactor(database): optimize query performance [RLKB-9012]
docs(readme): update installation guide [RLKB-3456]
test(auth): add unit tests for login [RLKB-7890]
chore(deps): update dependencies [RLKB-2468]
```

## 🚀 **Uso en GitLab CI**

### **.gitlab-ci.yml**
```yaml
stages:
  - validate
  - test
  - deploy

variables:
  # Opcional: configurar token como variable de CI/CD
  # JIRA_TOKEN: $JIRA_TOKEN

# Para commits (push en merge requests)
commit_jira_update:
  stage: validate
  script:
    - python scripts/jira-manage-tickets/jira_pipeline_workflow.py commit "$CI_COMMIT_MESSAGE"
  only:
    - merge_requests

# Para merges (integración a main)
merge_jira_update:
  stage: deploy
  script:
    - python scripts/jira-manage-tickets/jira_pipeline_workflow.py merge "$CI_COMMIT_MESSAGE"
  only:
    - main
```

## 📝 **Comentarios Automáticos**

### **Commit**
```
✨ Nueva funcionalidad en módulo 'scope':

descripción del cambio

Archivos modificados:
• file1.js
• file2.py

Estadísticas:
 2 files changed, 15 insertions(+), 3 deletions(-)

🤖 Comentario generado automáticamente por el pipeline de CI
```

### **Merge**
```
🎉 CAMBIOS INTEGRADOS - ✨ Nueva funcionalidad en módulo 'scope':

descripción del cambio

[archivos y estadísticas]

🚀 Cambios integrados y finalizados automáticamente por el pipeline de CI
```

### **Error de Estado**
```
❌ PIPELINE DETENIDO - Estado de ticket no válido

El ticket RLKB-XXXX se encuentra en estado 'X'.

Estados permitidos: [lista]
Estados no permitidos: [lista]

Acción requerida:
1. Mueva el ticket a estado activo
2. Vuelva a ejecutar el pipeline
```

## 🛠 **Mantenimiento**

### **Actualizar Token**
1. Generar nuevo token en: https://redlook.atlassian.net/plugins/servlet/ac/com.atlassian.oauth.atlassian-oauth-service-plugin/admin/oauth-tokens-list
2. Actualizar la variable `JIRA_TOKEN` en cada script
3. O configurar como variable de entorno en GitLab CI

### **Agregar Nuevos Proyectos**
1. Actualizar la lista de proyectos en `jira_tickets.py`
2. Modificar el JQL query según sea necesario

### **Cambios en Workflow**
1. Usar `get_transitions.py` para identificar nuevas transiciones
2. Actualizar IDs de transiciones en `jira_pipeline_workflow.py`
3. Probar con tickets de prueba

## 📞 **Soporte**

Para dudas o problemas con estos scripts:
- **Equipo DevOps**: jsanchez@sensia-solutions.com
- **Documentación**: Ver README_JIRA_INTEGRATION.md en directorio de desarrollo

---

**Versión**: 1.0  
**Última actualización**: 2026-03-23  
**Compatibilidad**: GitLab CI/CD, Jira Cloud, Python 3.7+
