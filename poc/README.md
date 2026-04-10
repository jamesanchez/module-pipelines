# POC - Module Pipelines con Shared Library

Este POC demuestra cómo funcionan las shared libraries y módulos en GitLab CI.

## 📁 Estructura del Proyecto

```
poc/
├── shared-library/
│   └── ci-templates/
│       └── modules/
│           ├── stages.yml              # Configuración de stages
│           ├── change_validation.yml   # Módulo de validación de cambios
│           ├── dummy1.yml              # Validación básica
│           ├── dummy2.yml              # Check de seguridad
│           ├── dummy3.yml              # Check de calidad
│           ├── dummy4.yml              # Pruebas de rendimiento
│           └── dummy5.yml              # Pruebas de integración
├── test-project/
│   └── .gitlab-ci.yml                 # Pipeline principal que usa todos los módulos
└── README.md
```

## 🚀 Cómo Funciona

### 1. Shared Library Structure

La shared library contiene módulos reutilizables:

- **stages.yml**: Define los stages del pipeline y configuraciones globales
- **change_validation.yml**: Valida cambios en el código
- **dummy1.yml** a **dummy5.yml**: Módulos de validación especializados

### 2. Pipeline Principal

El pipeline en `test-project/.gitlab-ci.yml`:

1. **Include** todos los módulos desde la shared library
2. **Variables** para configurar comportamiento
3. **Jobs** que extienden los templates de los módulos

### 3. Flujo de Ejecución

```
validate → security → quality → test → integration
```

## 📋 Módulos Disponibles

### Change Validation Module
- Valida cambios en el código
- Revisa estructura de archivos
- Configurable para saltar validaciones

### Dummy Modules

| Módulo | Función | Stage |
|--------|---------|-------|
| dummy1 | Validación básica | validate |
| dummy2 | Check de seguridad | security |
| dummy3 | Análisis de calidad | quality |
| dummy4 | Pruebas de rendimiento | test |
| dummy5 | Pruebas de integración | integration |

## 🔧 Configuración

### Variables del Pipeline

```yaml
variables:
  # Habilitar/deshabilitar módulos
  VALIDATION_ENABLED: "true"
  DUMMY1_ENABLED: "true"
  # ... etc

  # Configuraciones específicas
  QUALITY_THRESHOLD: "85"
  PERFORMANCE_TARGET: "900"
  SECURITY_LEVEL: "high"
```

### Cómo Llamar Funciones Específicas

Los módulos usan **extends** y **references**:

```yaml
# Extender un template
validate_code_changes:
  extends: .change_validation_template

# Referenciar funciones
script:
  - !reference [ .setup_functions ]
  - validate_change "$PROJECT_NAME"
```

## 🏃‍♂️ Cómo Usar

1. **Crear la shared library** en GitLab
2. **Subir los módulos** al repositorio `shared-library/ci-templates`
3. **Crear el proyecto de prueba** con el pipeline principal
4. **Ejecutar el pipeline** para ver la integración

## 📊 Resultados Esperados

El pipeline ejecutará:
- ✅ Validación de cambios
- 🔒 Análisis de seguridad
- 📊 Verificación de calidad
- ⚡ Pruebas de rendimiento
- 🔗 Tests de integración

## 🎯 Conceptos Clave

1. **Modularidad**: Cada módulo es independiente y reutilizable
2. **Herencia**: Los jobs extienden templates base
3. **Referencias**: Se pueden llamar funciones específicas
4. **Configuración**: Variables controlan el comportamiento
5. **Dependencias**: `needs` establece el orden de ejecución

## 🔄 Personalización

Para agregar nuevos módulos:

1. Crear archivo `.yml` en `modules/`
2. Definir templates con `.template` suffix
3. Incluir en el pipeline principal con `include`
4. Configurar variables y reglas

Este POC demuestra la flexibilidad y potencia de las shared libraries en GitLab CI!
