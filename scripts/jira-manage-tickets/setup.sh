#!/bin/bash
# Jira Management Scripts - Setup Script
# Este script configura el entorno para los scripts de Jira

set -e

echo "🚀 Jira Management Scripts - Setup"
echo "=================================="

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Verificar pip
if ! command -v pip &> /dev/null; then
    echo "❌ pip is required but not installed."
    exit 1
fi

# Instalar dependencias
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Verificar configuración
echo "🔧 Checking configuration..."

# Verificar que el token esté configurado
if grep -q "ATATT3xFfGF0" config.py; then
    echo "✅ Jira token found in config.py"
else
    echo "⚠️  Please update JIRA_TOKEN in config.py"
fi

# Verificar dominio y email
if grep -q "redlook.atlassian.net" config.py; then
    echo "✅ Jira domain configured"
else
    echo "⚠️  Please update JIRA_DOMAIN in config.py"
fi

if grep -q "@sensia-solutions.com" config.py; then
    echo "✅ Jira email configured"
else
    echo "⚠️  Please update JIRA_EMAIL in config.py"
fi

# Crear directorio de logs si no existe
mkdir -p logs

# Test de conexión
echo "🔍 Testing Jira connection..."
python3 -c "
import sys
sys.path.append('.')
from config import JIRA_TOKEN, JIRA_DOMAIN, JIRA_EMAIL
import requests

url = f'https://{JIRA_DOMAIN}/rest/api/3/myself'
headers = {'Accept': 'application/json'}

try:
    response = requests.get(url, headers=headers, auth=(JIRA_EMAIL, JIRA_TOKEN))
    if response.status_code == 200:
        user_data = response.json()
        print(f'✅ Connection successful! User: {user_data.get(\"displayName\", \"Unknown\")}')
    else:
        print(f'❌ Connection failed: {response.status_code}')
        sys.exit(1)
except Exception as e:
    print(f'❌ Exception: {str(e)}')
    sys.exit(1)
"

echo ""
echo "✅ Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Update config.py with your Jira credentials"
echo "2. Test with: python3 jira_tickets.py"
echo "3. Check gitlab-ci-example.yml for CI/CD integration"
echo ""
echo "📚 Documentation available in README.md"
