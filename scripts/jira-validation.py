#!/usr/bin/env python3
"""
JIRA Validation Script for Sensia Flow
Validates Conventional Commits, Branch Naming, and JIRA ticket status
"""

import re
import subprocess
import sys
import os
import requests
import json
from datetime import datetime

def validate_conventional_commit():
    """Validate if the commit follows Conventional Commits standard"""
    try:
        commit_hash = os.environ.get('CI_COMMIT_SHA')
        commit_message = subprocess.check_output(['git', 'log', '--format=%B', '-n', '1', commit_hash]).decode('utf-8').strip()
        
        # Conventional Commits patterns
        patterns = [
            r'^(feat|fix|docs|style|refactor|test|chore|perf|ci|build|revert)(\(.+\))?: .{1,50}(\(.+\))?$',
            r'^(feat|fix|docs|style|refactor|test|chore|perf|ci|build|revert)(\(.+\))?: .{1,50}$'
        ]
        
        is_conventional = any(re.match(pattern, commit_message, re.IGNORECASE) for pattern in patterns)
        
        if is_conventional:
            print(f'✅ Conventional Commit válido: {commit_message}')
            return True
        else:
            print(f'❌ Conventional Commit inválido: {commit_message}')
            print('📋 Formato esperado: type(scope): description')
            print('📋 Tipos permitidos: feat, fix, docs, style, refactor, test, chore, perf, ci, build, revert')
            return False
    except Exception as e:
        print(f'❌ Error validando Conventional Commit: {e}')
        return False

def validate_branch_naming():
    """Validate branch naming conventions and extract JIRA code"""
    try:
        branch_name = os.environ.get('CI_COMMIT_REF_NAME', '')
        
        # Branch naming patterns
        patterns = [
            r'^(main|master)$',
            r'^develop$',
            r'^qa$',
            r'^prod/.*$',
            r'^feat/[A-Z]+-[0-9]+-.+$',
            r'^spec/[A-Z]+-[0-9]+-.+$',
            r'^fix/[A-Z]+-[0-9]+-.+$',
            r'^hotfix/[A-Z]+-[0-9]+-.+$',
            r'^release/.*$',
            r'^dist/.*$'
        ]
        
        # Extract JIRA code
        jira_code_match = re.search(r'([A-Z]+-[0-9]+)', branch_name)
        jira_code = jira_code_match.group(1) if jira_code_match else None
        
        is_valid_branch = any(re.match(pattern, branch_name, re.IGNORECASE) for pattern in patterns)
        
        if is_valid_branch:
            print(f'✅ Branch naming válido: {branch_name}')
            if jira_code:
                print(f'🎫 JIRA Code detectado: {jira_code}')
                # Save to environment file
                with open('jira_code.env', 'w') as f:
                    f.write(f'JIRA_CODE={jira_code}\n')
            else:
                print('ℹ️ Branch sin JIRA code detectado')
                with open('jira_code.env', 'w') as f:
                    f.write('JIRA_CODE=\n')
            return True
        else:
            print(f'❌ Branch naming inválido: {branch_name}')
            print('📋 Formatos permitidos:')
            print('   - feat/JIRA-CODE-descripcion')
            print('   - spec/JIRA-CODE-descripcion')
            print('   - fix/JIRA-CODE-descripcion')
            print('   - hotfix/JIRA-CODE-descripcion')
            print('   - prod/nombre-producto')
            print('   - dist/nombre-dist')
            return False
    except Exception as e:
        print(f'❌ Error validando branch naming: {e}')
        return False

def validate_jira_status():
    """Validate JIRA ticket status"""
    try:
        jira_code = os.environ.get('JIRA_CODE', '')
        
        if not jira_code:
            print('ℹ️ Sin JIRA code, omitiendo validación de ticket')
            with open('jira_status.env', 'w') as f:
                f.write('JIRA_STATUS_BLOCKED=false\n')
            return True
        
        jira_url = os.environ.get('JIRA_URL', 'https://redlook.atlassian.net')
        jira_user = os.environ.get('JIRA_USER', 'gitlab-bot')
        jira_token = os.environ.get('JIRA_TOKEN', '')
        
        if not jira_token:
            print('⚠️ JIRA_TOKEN no configurado, omitiendo validación de JIRA')
            with open('jira_status.env', 'w') as f:
                f.write('JIRA_STATUS_BLOCKED=false\n')
            return True
        
        # Get ticket information
        api_url = f'{jira_url}/rest/api/2/issue/{jira_code}'
        headers = {'Content-Type': 'application/json'}
        auth = (jira_user, jira_token)
        
        response = requests.get(api_url, headers=headers, auth=auth, timeout=30)
        
        if response.status_code == 200:
            issue_data = response.json()
            status = issue_data['fields']['status']['name']
            summary = issue_data['fields']['summary']
            
            print(f'📋 Ticket {jira_code}: {summary}')
            print(f'📊 Estatus actual: {status}')
            
            # Validate allowed status
            allowed_statuses = ['In Progress', 'To Do', 'Code Review', 'Testing', 'Ready for QA']
            blocked_statuses = ['Done', 'Closed', 'Resolved', "Won't Do"]
            
            if status in blocked_statuses:
                print(f'❌ Ticket {jira_code} está en estatus bloqueado: {status}')
                print('🔄 El ticket debe estar en progreso para continuar')
                with open('jira_status.env', 'w') as f:
                    f.write('JIRA_STATUS_BLOCKED=true\n')
                return False
            elif status in allowed_statuses:
                print(f'✅ Ticket {jira_code} en estatus permitido: {status}')
                with open('jira_status.env', 'w') as f:
                    f.write('JIRA_STATUS_BLOCKED=false\n')
                return True
            else:
                print(f'⚠️ Ticket {jira_code} en estatus desconocido: {status}')
                with open('jira_status.env', 'w') as f:
                    f.write('JIRA_STATUS_BLOCKED=false\n')
                return True
        elif response.status_code == 404:
            print(f'❌ Ticket {jira_code} no encontrado en JIRA')
            with open('jira_status.env', 'w') as f:
                f.write('JIRA_STATUS_BLOCKED=true\n')
            return False
        else:
            print(f'❌ Error consultando JIRA: {response.status_code}')
            with open('jira_status.env', 'w') as f:
                f.write('JIRA_STATUS_BLOCKED=true\n')
            return False
            
    except requests.exceptions.RequestException as e:
        print(f'⚠️ Error de conexión con JIRA: {e}')
        with open('jira_status.env', 'w') as f:
            f.write('JIRA_STATUS_BLOCKED=false\n')
        return True
    except Exception as e:
        print(f'❌ Error validando JIRA status: {e}')
        return False

def comment_jira_ticket():
    """Add comment to JIRA ticket about pipeline execution"""
    try:
        jira_code = os.environ.get('JIRA_CODE', '')
        jira_token = os.environ.get('JIRA_TOKEN', '')
        
        if not jira_code or not jira_token:
            print('ℹ️ Sin JIRA code o token, omitiendo comentario')
            return True
        
        jira_url = os.environ.get('JIRA_URL', 'https://redlook.atlassian.net')
        jira_user = os.environ.get('JIRA_USER', 'gitlab-bot')
        ci_pipeline_url = os.environ.get('CI_PIPELINE_URL', '')
        ci_commit_sha = os.environ.get('CI_COMMIT_SHA', '')
        ci_commit_ref_name = os.environ.get('CI_COMMIT_REF_NAME', '')
        jira_status_blocked = os.environ.get('JIRA_STATUS_BLOCKED', 'false')
        
        # Create comment in JIRA
        api_url = f'{jira_url}/rest/api/2/issue/{jira_code}/comment'
        headers = {'Content-Type': 'application/json'}
        auth = (jira_user, jira_token)
        
        # Build comment message
        status_icon = '✅' if jira_status_blocked == 'false' else '❌'
        comment_body = f'''
{status_icon} **GitLab CI/CD Pipeline Execution**

* **Pipeline:** [{ci_pipeline_url}]({ci_pipeline_url})
* **Commit:** {ci_commit_sha}
* **Branch:** {ci_commit_ref_name}
* **Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC
* **Status:** {'PASSED' if jira_status_blocked == 'false' else 'FAILED'}

---

🤖 *Comment posted automatically by GitLab CI/CD*
'''
        
        response = requests.post(api_url, headers=headers, auth=auth, json={'body': comment_body}, timeout=30)
        
        if response.status_code == 201:
            print('✅ Comentario agregado exitosamente en JIRA')
            return True
        else:
            print(f'❌ Error agregando comentario: {response.status_code}')
            print(response.text)
            return False
            
    except Exception as e:
        print(f'❌ Error comentando en JIRA: {e}')
        return False

def main():
    """Main validation function"""
    print('🔍 Iniciando validación del Sensia Flow...')
    
    # Load JIRA code if exists
    if os.path.exists('jira_code.env'):
        with open('jira_code.env', 'r') as f:
            for line in f:
                if '=' in line:
                    key, value = line.strip().split('=', 1)
                    os.environ[key] = value
    
    # 1. Validate Conventional Commit
    if not validate_conventional_commit():
        print('❌ Validación de Conventional Commit falló')
        sys.exit(1)
    
    # 2. Validate Branch Naming
    if not validate_branch_naming():
        print('❌ Validación de Branch Naming falló')
        sys.exit(1)
    
    # 3. Validate JIRA Status
    if not validate_jira_status():
        print('⚠️ Validación de JIRA falló, pero el pipeline continuará')
    
    # Load JIRA status
    if os.path.exists('jira_status.env'):
        with open('jira_status.env', 'r') as f:
            for line in f:
                if '=' in line:
                    key, value = line.strip().split('=', 1)
                    os.environ[key] = value
    
    # 4. Comment in JIRA
    comment_jira_ticket()
    
    # 5. Final validation
    print('🔍 Resumen de validación:')
    print('   - Conventional Commit: ✅')
    print('   - Branch Naming: ✅')
    print(f'   - JIRA Code: {os.environ.get("JIRA_CODE", "N/A")}')
    print(f'   - JIRA Status: {os.environ.get("JIRA_STATUS_BLOCKED", "N/A")}')
    
    # Allow pipeline to continue even if JIRA is blocked
    if os.environ.get('JIRA_STATUS_BLOCKED') == 'true':
        print('⚠️ Validación de JIRA falló, pero el pipeline continuará')
        print(f'📋 Por favor, revisa el estatus del ticket {os.environ.get("JIRA_CODE")}')
        sys.exit(0)  # Don't stop the pipeline
    
    print('✅ Validación del Sensia Flow completada exitosamente')

if __name__ == '__main__':
    main()
