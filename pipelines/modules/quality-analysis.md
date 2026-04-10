# Quality Analysis Module Documentation

## Overview

The **Quality Analysis Module** provides comprehensive code quality assessment for full-stack applications with Python backend and Vue.js frontend. It implements Sensia corporate development standards and generates detailed reports for DevSecOps teams.

## Architecture

### Stages Implemented
- **validate** - Basic repository validation
- **lint** - Code quality analysis (backend + frontend)
- **test** - Test execution and coverage
- **report** - Consolidated reporting

### Jobs Overview
1. **validate** - Repository structure validation
2. **backend-lint** - Python code quality analysis
3. **frontend-lint** - Vue.js/TypeScript code quality analysis
4. **backend-test** - Python tests and coverage
5. **frontend-test** - Vue.js tests and coverage
6. **frontend-compliance-check** - Corporate standards validation
7. **consolidated-reports** - Unified reporting dashboard

## Generated Reports

### Backend Analysis (4 reports)
- **pylint-report.json** - Python code quality analysis with scoring
- **flake8-report.txt** - Python style guide enforcement (PEP8)
- **black-report.txt** - Python code formatting check
- **isort-report.txt** - Python import sorting validation

### Frontend Analysis (5 reports)
- **eslint-report.json** - 1,282 ESLint issues detailed analysis
- **prettier-report.txt** - 71 files with formatting issues
- **frontend-lint-report.html** - Interactive HTML visualization of ESLint issues
- **frontend/.eslintrc.cjs** - Corporate ESLint configuration (CJS format)
- **frontend/.prettierrc.json** - Corporate Prettier configuration

### Test Reports (6 reports)
- **backend/test-results.xml** - Python JUnit XML test results
- **backend/coverage.xml** - Python Cobertura coverage report
- **backend/htmlcov/** - Python HTML coverage dashboard
- **frontend/test-results.xml** - Vue.js JUnit XML test results
- **frontend/coverage/** - Vue.js HTML coverage dashboard
- **frontend/coverage/cobertura-coverage.xml** - Vue.js Cobertura coverage

### Corporate Compliance (1 report)
- **corporate-compliance-report.json** - Corporate standards validation with compliance status

### Consolidated Dashboard (1 report)
- **final-report/index.html** - Interactive HTML dashboard with all reports

## Total Reports Generated: **21 individual reports + 1 consolidated dashboard**

## Report Details

### 1. Backend Lint Reports

#### pylint-report.json
```json
{
  "issues": [...],
  "score": 8.5,
  "stats": {
    "fatal": 0,
    "error": 5,
    "warning": 12,
    "refactor": 8,
    "convention": 3
  }
}
```

#### flake8-report.txt
```
backend/src/models/user.py:45:80: E501 line too long (85 > 88 characters)
backend/src/services/auth.py:23:5: E302 expected 2 blank lines, found 1
backend/src/utils/helpers.py:67:9: W503 line break before binary operator
```

#### black-report.txt
```
--- backend/src/main.py
+++ backend/src/main.py
@@ -1,5 +1,5 @@
 import os
-import sys, json
+import json
 import logging
```

#### isort-report.txt
```
backend/src/__init__.py
@@ -1,3 +1,3 @@
-import os
-import sys
+import os
+import sys
 from .config import settings
```

### 2. Frontend Lint Reports

#### eslint-report.json
```json
[
  {
    "filePath": "src/components/Dashboard.vue",
    "message": "Component name should always be multi-word",
    "line": 1,
    "column": 1,
    "severity": 2,
    "ruleId": "vue/multi-word-component-names"
  },
  {
    "filePath": "src/services/api.ts",
    "message": "Unexpected any. Specify a different type",
    "line": 15,
    "column": 35,
    "severity": 2,
    "ruleId": "@typescript-eslint/no-explicit-any"
  }
]
```

#### prettier-report.txt
```
frontend/src/components/UserCard.vue
[error] frontend/src/components/UserCard.vue:1:1
[error] Code style issues found in the above file. Forgot to run Prettier?

frontend/src/utils/helpers.ts
[error] frontend/src/utils/helpers.ts:23:1
[error] Code style issues found in the above file. Forgot to run Prettier?
```

#### frontend-lint-report.html
Interactive HTML dashboard featuring:
- Issue summary with counts (errors, warnings, files affected)
- File-by-file breakdown with severity indicators
- Expandable issue details with line numbers
- Responsive design with corporate styling

### 3. Test Coverage Reports

#### Backend Coverage
- **coverage.xml**: Cobertura XML format for CI integration
- **htmlcov/**: Interactive HTML coverage report with:
  - Module coverage percentages
  - Line-by-line coverage visualization
  - Branch coverage analysis
  - Missing coverage indicators

#### Frontend Coverage
- **cobertura-coverage.xml**: Cobertura XML for CI integration
- **coverage/**: HTML coverage dashboard with:
  - Component coverage metrics
  - Statement/branch/function coverage
  - Uncovered code highlighting
  - Coverage trend analysis

### 4. Corporate Compliance Report

#### corporate-compliance-report.json
```json
{
  "timestamp": "2026-03-06T09:15:30Z",
  "compliance_issues": 2,
  "status": "NON_COMPLIANT",
  "checks": {
    "scripts_present": true,
    "prettier_config": true,
    "prettier_ignore": false,
    "eslint_config": true,
    "eslint_corporate": true
  },
  "violations": [
    "Missing .prettierignore file",
    "ESLint configuration missing corporate parser options"
  ]
}
```

### 5. Consolidated Dashboard

#### final-report/index.html
Comprehensive HTML dashboard featuring:

**Summary Section:**
- 5 analysis jobs status
- 20+ individual reports overview
- Full-stack technology stack indicators
- Corporate compliance status

**Frontend Analysis Section:**
- ESLint reports (JSON + HTML)
- Prettier formatting report
- Test coverage dashboard
- Configuration file validation
- Interactive issue visualization

**Backend Analysis Section:**
- Python quality metrics (Pylint, Flake8, Black, isort)
- Test coverage HTML dashboard
- JUnit XML results
- Code style enforcement reports

**Corporate Compliance Section:**
- Standards validation status
- Configuration file checks
- Compliance scoring
- Violation details

**Report Summary:**
- Total reports count
- Analysis jobs overview
- Technology stack details
- Corporate standards reference

## Corporate Standards Enforced

### Frontend Standards
- **ESLint 8.x** with corporate configuration
- **Prettier 3.x** with corporate formatting rules
- **Vue 3 + TypeScript** strict mode
- **Multi-word component names** enforcement
- **Explicit emits** requirement
- **No unused components** validation
- **Attribute hyphenation** (always)
- **No mutating props** enforcement
- **TypeScript strict typing** (no `any`)
- **Function line limits** (30 lines max)

### Backend Standards
- **Python 3.11** with type hints
- **Pylint** quality scoring (minimum 5.0)
- **Flake8** style guide (PEP8 compliance)
- **Black** code formatting
- **isort** import sorting
- **Test coverage** reporting
- **JUnit XML** test results

### Integration Standards
- **GitLab CI/CD** pipeline integration
- **Cobertura** coverage reporting
- **JUnit** test result format
- **JSON** structured reporting
- **HTML** interactive dashboards
- **Corporate compliance** validation

## Usage

### Including in Pipeline
```yaml
include:
  - project: 'devops/module-pipelines'
    file: '/pipelines/modules/quality-analysis.yml'
    ref: 'main'
```

### Required Stages
```yaml
stages:
  - validate
  - lint
  - test
  - report
```

### Environment Variables
```yaml
variables:
  PYLINT_QUALITY_GATE: "5.0"
  ESLINT_MAX_LINES_FUNCTION: "30"
  CORPORATE_STANDARDS_ENFORCED: "true"
```

## Artifacts and Retention

### Artifact Structure
```
final-report/
├── frontend/
│   ├── lint/
│   │   ├── eslint-report.json
│   │   ├── prettier-report.txt
│   │   └── frontend-lint-report.html
│   ├── coverage/
│   ├── .eslintrc.cjs
│   ├── .prettierrc.json
│   └── test-results.xml
├── backend/
│   ├── tests/
│   │   └── test-results.xml
│   └── coverage/
│       ├── coverage.xml
│       └── htmlcov/
├── pylint-report.json
├── corporate-compliance-report.json
└── index.html
```

### Retention Policy
- **Individual reports**: 2 days
- **Consolidated dashboard**: 2 days
- **Exposure**: 'Visualizar Reporte de Calidad'

## Required Files and Directory Structure

### Backend Required Structure
```
backend/
├── src/                    # Python source code
│   ├── __init__.py
│   ├── main.py
│   ├── models/
│   ├── services/
│   └── utils/
└── tests/                   # Python test files (REQUIRED)
    ├── __init__.py
    ├── test_main.py
    ├── test_models.py
    └── test_services.py
```

### Frontend Required Structure
```
frontend/
├── src/                    # Vue.js source code
│   ├── components/
│   ├── views/
│   ├── services/
│   ├── stores/
│   └── types/
├── tests/                   # Vue.js test files (OPTIONAL)
│   └── unit/
├── .eslintrc.cjs            # ESLint configuration (REQUIRED)
├── .prettierrc.json         # Prettier configuration (REQUIRED)
├── .prettierignore           # Prettier ignore patterns (REQUIRED)
└── package.json              # NPM configuration with scripts (REQUIRED)
```

### Required Files Details

#### Backend (Python)
- **`backend/tests/` directory**: Required for test execution
  - Must contain at least one test file
  - Example: `backend/tests/test_main.py`
  - Tests will be skipped with warning if directory missing or empty

#### Frontend (Vue.js)
- **`frontend/.eslintrc.cjs`**: ESLint configuration (CJS format)
  - Must use corporate standards (vue-eslint-parser, @typescript-eslint/parser)
  - Must include corporate plugins and rules
- **`frontend/.prettierrc.json`**: Prettier configuration
  - Must include corporate formatting rules
- **`frontend/.prettierignore`**: Prettier ignore patterns
  - Must include standard ignore patterns (node_modules, dist, etc.)
- **`frontend/package.json`**: NPM configuration
  - Must include scripts: `lint:check`, `format:check`, `test`

### Missing File Handling

When required files are missing, the module will:

#### Backend Tests Missing
```
❌ TESTS DIRECTORY NOT FOUND
📁 Required: backend/tests/
📝 Create test files in: backend/tests/
💡 Example: backend/tests/test_main.py

⚠️ Skipping backend tests - no test directory found
📋 Creating placeholder for test results...
```

#### Backend Directory Missing
```
❌ BACKEND DIRECTORY NOT FOUND
📁 Required: backend/
📝 Expected structure:
   backend/
   ├── src/
   └── tests/

⚠️ Skipping backend analysis - no backend directory found
```

#### Frontend Configuration Missing
```
❌ .prettierrc.json missing
❌ .prettierignore missing
❌ .eslintrc.cjs missing
❌ Missing corporate scripts in package.json
Required: lint:check, format:check, test
```

### Placeholder Reports

When tests are missing, placeholder reports are generated:

#### JUnit XML Placeholder
```xml
<?xml version="1.0" encoding="utf-8"?>
<testsuites>
  <testsuite name="placeholder" tests="0" failures="0" errors="0" time="0">
    <testcase name="placeholder_test" classname="placeholder" time="0">
      <skipped message="No tests found - backend/tests/ directory missing or empty"/>
    </testcase>
  </testsuite>
</testsuites>
```

#### Coverage XML Placeholder
```xml
<?xml version="1.0"?>
<coverage version="6.5.0" timestamp="1666666666" lines-valid="0" lines-covered="0" line-rate="0">
  <sources>
    <source>backend/src</source>
  </sources>
  <packages/>
</coverage>
```

#### HTML Coverage Placeholder
```html
<!DOCTYPE html>
<html>
<head><title>Backend Coverage - No Tests Found</title></head>
<body>
  <h1>📊 Backend Coverage Report</h1>
  <p><strong>⚠️ No tests found</strong></p>
  <p>Required directory: <code>backend/tests/</code></p>
  <p>Create test files to generate coverage reports.</p>
</body>
</html>
```

## Integration Notes

### GitLab Integration
- **JUnit reports**: Automatic test result parsing
- **Coverage reports**: Automatic coverage visualization
- **Artifacts**: Downloadable report packages
- **Expose as**: Direct dashboard access

### CI/CD Pipeline Flow
1. **validate** → Repository structure validation
2. **lint** → Parallel backend/frontend analysis
3. **test** → Parallel test execution with coverage
4. **report** → Consolidated dashboard generation

### Failure Handling
- **Lint jobs**: `allow_failure: true` (continue on issues)
- **Compliance check**: `allow_failure: false` (block on violations)
- **Test jobs**: `allow_failure: true` (continue on test failures)
- **Report generation**: Always executes (collects all available data)

## Troubleshooting

### Common Issues
1. **Missing Node.js dependencies**: Check `package.json` scripts
2. **Python tools not found**: Verify pip installations
3. **Coverage reports missing**: Check test discovery patterns
4. **Compliance failures**: Review corporate configuration files

### Debug Commands
```bash
# Check frontend scripts
cd frontend && npm run lint:check && npm run format:check

# Check backend tools
cd backend && pylint --version && flake8 --version

# Validate compliance
cat corporate-compliance-report.json | jq '.status'
```

## Maintenance

### Version Requirements
- **Node.js**: 18.x
- **Python**: 3.11.x
- **ESLint**: 8.x (no Flat Config)
- **Prettier**: 3.x
- **Vue**: 3.x
- **TypeScript**: 5.x

### Updates Required
- **ESLint plugins**: Regular updates for security
- **Node.js**: LTS version updates
- **Python tools**: Pip package updates
- **Corporate standards**: Annual review and updates
