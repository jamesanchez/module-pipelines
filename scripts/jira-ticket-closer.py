#!/usr/bin/env python3
"""
JIRA Ticket Closer Script
Automatically closes JIRA tickets when code is merged to main
"""

import re
import subprocess
import sys
import os
import requests
import json
from datetime import datetime

def extract_jira_code_from_commit():
    """Extract JIRA code from the latest commit message"""
    try:
        commit_hash = os.environ.get('CI_COMMIT_SHA')
        commit_message = subprocess.check_output(['git', 'log', '--format=%B', '-n', '1', commit_hash]).decode('utf-8').strip()
        
        # Extract JIRA code from commit message
        jira_code_match = re.search(r'([A-Z]+-[0-9]+)', commit_message)
        jira_code = jira_code_match.group(1) if jira_code_match else None
        
        if jira_code:
            print(f'🎫 JIRA Code detectado en commit: {jira_code}')
        else:
            print('ℹ️ Sin JIRA code en el commit, omitiendo cierre de ticket')
        
        return jira_code
    except Exception as e:
        print(f'❌ Error extrayendo JIRA code del commit: {e}')
        return None

def get_ticket_transitions(jira_code, jira_url, auth):
    """Get available transitions for a JIRA ticket"""
    try:
        transitions_url = f'{jira_url}/rest/api/2/issue/{jira_code}/transitions'
        headers = {'Content-Type': 'application/json'}
        
        response = requests.get(transitions_url, headers=headers, auth=auth, timeout=30)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f'❌ Error obteniendo transiciones: {response.status_code}')
            return None
    except Exception as e:
        print(f'❌ Error obteniendo transiciones: {e}')
        return None

def close_jira_ticket(jira_code, jira_url, auth):
    """Close JIRA ticket with appropriate transition"""
    try:
        # Get current ticket info
        api_url = f'{jira_url}/rest/api/2/issue/{jira_code}'
        headers = {'Content-Type': 'application/json'}
        
        response = requests.get(api_url, headers=headers, auth=auth, timeout=30)
        
        if response.status_code != 200:
            print(f'❌ Error obteniendo información del ticket: {response.status_code}')
            return False
        
        issue_data = response.json()
        current_status = issue_data['fields']['status']['name']
        summary = issue_data['fields']['summary']
        
        print(f'📋 Ticket {jira_code}: {summary}')
        print(f'📊 Estatus actual: {current_status}')
        
        # Get available transitions
        transitions_data = get_ticket_transitions(jira_code, jira_url, auth)
        if not transitions_data:
            return False
        
        transitions = transitions_data['transitions']
        
        # Find transition to 'Done', 'Closed' or 'Resolved'
        target_transitions = ['Done', 'Closed', 'Resolved']
        transition_id = None
        target_status = None
        
        for transition in transitions:
            if transition['to']['name'] in target_transitions:
                transition_id = transition['id']
                target_status = transition['to']['name']
                break
        
        if not transition_id:
            print(f'⚠️ No se encontró transición para cerrar el ticket {jira_code}')
            print('📋 Transiciones disponibles:')
            for transition in transitions:
                print(f'   - {transition["to"]["name"]} (ID: {transition["id"]})')
            return False
        
        # Execute transition
        transition_data = {
            'transition': {
                'id': transition_id
            },
            'update': {
                'comment': [{
                    'add': {
                        'body': f'''
✅ **Ticket cerrado automáticamente**

* **Pipeline:** [{os.environ.get('CI_PIPELINE_URL', '')}]({os.environ.get('CI_PIPELINE_URL', '')})
* **Commit:** {os.environ.get('CI_COMMIT_SHA', '')}
* **Branch:** main
* **Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC
* **Previous Status:** {current_status}
* **New Status:** {target_status}

---

🤖 *Ticket closed automatically by GitLab CI/CD merge to main*
'''
                    }
                }]
            }
        }
        
        transitions_url = f'{jira_url}/rest/api/2/issue/{jira_code}/transitions'
        close_response = requests.post(transitions_url, headers=headers, auth=auth, json=transition_data, timeout=30)
        
        if close_response.status_code == 204:
            print(f'✅ Ticket {jira_code} cerrado exitosamente (estatus: {target_status})')
            return True
        else:
            print(f'❌ Error cerrando ticket: {close_response.status_code}')
            print(close_response.text)
            return False
            
    except Exception as e:
        print(f'❌ Error cerrando ticket: {e}')
        return False

def main():
    """Main function to close JIRA tickets"""
    print('🔄 Procesando cierre de ticket JIRA (merge a main)...')
    
    # Extract JIRA code from commit
    jira_code = extract_jira_code_from_commit()
    
    if not jira_code:
        print('ℹ️ Sin JIRA code en el commit, omitiendo cierre de ticket')
        sys.exit(0)
    
    # Get JIRA configuration
    jira_url = os.environ.get('JIRA_URL', 'https://redlook.atlassian.net')
    jira_user = os.environ.get('JIRA_USER', 'gitlab-bot')
    jira_token = os.environ.get('JIRA_TOKEN', '')
    
    if not jira_token:
        print('⚠️ JIRA_TOKEN no configurado, omitiendo cierre de ticket')
        sys.exit(0)
    
    # Close the ticket
    auth = (jira_user, jira_token)
    success = close_jira_ticket(jira_code, jira_url, auth)
    
    if success:
        print('✅ Proceso de cierre de ticket completado exitosamente')
        sys.exit(0)
    else:
        print('❌ Error en el proceso de cierre de ticket')
        sys.exit(1)

if __name__ == '__main__':
    main()
