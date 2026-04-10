#!/usr/bin/env python3
"""
Jira Pipeline Integration Script with Workflow Management
Automatically updates Jira tickets based on commit messages and pipeline events
"""

import requests
import json
import sys
import re
import os
from datetime import datetime

# Jira configuration
JIRA_TOKEN = ""
JIRA_DOMAIN = "redlook.atlassian.net"
JIRA_EMAIL = "jsanchez@sensia-solutions.com"

# Valid active statuses for pipeline execution
ACTIVE_STATUSES = [
    "1 - TO DO", 
    "2 - EN CURSO",
    "3 - EN REVISION",
    "4 - EN TEST", 
    "5 - EN PRUEBAS",
    "4 - MEZCLADO Y PREPARADO",
    "0 - ON HOLD"
]

# Terminal statuses (should not allow pipeline)
TERMINAL_STATUSES = [
    "6 - FINALIZADA",
    "6 - NO PROCEDE", 
    "0 - NO DEFINIDA"
]

# Workflow transitions mapping
WORKFLOW_TRANSITIONS = {
    "start": {
        "from": ["1 - TO DO"],
        "to": "2 - EN CURSO",
        "transition_id": "51",
        "transition_name": "Start Task"
    },
    "progress": {
        "from": ["1 - TO DO"],
        "to": "2 - EN CURSO", 
        "transition_id": "51",
        "transition_name": "Start Task"
    },
    "review": {
        "from": ["2 - EN CURSO"],
        "to": "3 - EN REVISION",
        "transition_id": "61",  # Need to verify this ID
        "transition_name": "Ready for Review"
    },
    "test": {
        "from": ["3 - EN REVISION"],
        "to": "4 - EN TEST",
        "transition_id": "81",  # Need to verify this ID
        "transition_name": "Start Testing"
    },
    "approve": {
        "from": ["4 - EN TEST"],
        "to": "5 - EN PRUEBAS", 
        "transition_id": "91",  # Need to verify this ID
        "transition_name": "Tests Passed"
    },
    "complete": {
        "from": ["5 - EN PRUEBAS"],
        "to": "3 - TRABAJO TERMINADO",
        "transition_id": "71",
        "transition_name": "Complete Work"
    },
    "finish": {
        "from": ["3 - TRABAJO TERMINADO"],
        "to": "6 - FINALIZADA", 
        "transition_id": "101",
        "transition_name": "Tests_OK"
    }
}

def get_ticket_status(ticket_key):
    """Get current status of a Jira ticket"""
    
    url = f"https://{JIRA_DOMAIN}/rest/api/3/issue/{ticket_key}"
    headers = {
        "Accept": "application/json"
    }
    
    params = {
        "fields": "status"
    }
    
    try:
        response = requests.get(url, headers=headers, auth=(JIRA_EMAIL, JIRA_TOKEN), params=params)
        
        if response.status_code == 200:
            data = response.json()
            status_name = data['fields']['status']['name']
            return status_name
        else:
            print(f"Error getting ticket status: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"Exception getting ticket status: {str(e)}")
        return None

def get_ticket_transitions(ticket_key):
    """Get all available transitions for a ticket"""
    
    url = f"https://{JIRA_DOMAIN}/rest/api/3/issue/{ticket_key}/transitions"
    headers = {
        "Accept": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, auth=(JIRA_EMAIL, JIRA_TOKEN))
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error getting transitions: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"Exception getting transitions: {str(e)}")
        return None

def validate_ticket_status(ticket_key):
    """Validate that ticket is in an active status for pipeline execution"""
    
    status = get_ticket_status(ticket_key)
    
    if not status:
        print(f"❌ Could not determine status for ticket {ticket_key}")
        return False, status
    
    print(f"📊 Current ticket status: {status}")
    
    # Check if status is terminal (should stop pipeline)
    if status in TERMINAL_STATUSES:
        print(f"❌ Ticket {ticket_key} is in terminal status '{status}'")
        print(f"   Pipeline cannot proceed with tickets in status: {', '.join(TERMINAL_STATUSES)}")
        print(f"   Please move ticket to an active status first")
        return False, status
    
    # Check if status is active
    if status in ACTIVE_STATUSES:
        print(f"✅ Ticket {ticket_key} is in active status '{status}' - Pipeline can proceed")
        return True, status
    
    # Unknown status - warn but allow
    print(f"⚠️  Ticket {ticket_key} has unknown status '{status}'")
    print(f"   Proceeding with caution...")
    return True, status

def execute_transition(ticket_key, transition_id):
    """Execute a specific transition"""
    
    url = f"https://{JIRA_DOMAIN}/rest/api/3/issue/{ticket_key}/transitions"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    transition_data = {
        "transition": {
            "id": transition_id
        }
    }
    
    try:
        response = requests.post(url, headers=headers, auth=(JIRA_EMAIL, JIRA_TOKEN), json=transition_data)
        
        if response.status_code == 204:
            return True
        else:
            print(f"Error executing transition {transition_id}: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"Exception executing transition: {str(e)}")
        return False

def find_transition_id(ticket_key, target_status):
    """Find the transition ID that leads to a specific status"""
    
    transitions_data = get_ticket_transitions(ticket_key)
    
    if not transitions_data:
        return None
    
    for transition in transitions_data.get('transitions', []):
        to_status = transition['to']['name']
        if target_status.lower() in to_status.lower():
            return transition['id']
    
    return None

def advance_workflow(ticket_key, action):
    """Advance ticket through workflow based on action"""
    
    current_status = get_ticket_status(ticket_key)
    
    if not current_status:
        return False, f"Could not get current status for ticket {ticket_key}"
    
    print(f"🔄 Current status: {current_status}")
    print(f"🎯 Action: {action}")
    
    # Handle workflow advancement
    if action == "start" or action == "progress":
        # Move TO DO -> EN CURSO
        if current_status == "1 - TO DO":
            transition_id = "51"  # Start Task
            if execute_transition(ticket_key, transition_id):
                new_status = get_ticket_status(ticket_key)
                return True, f"Moved from TO DO to {new_status}"
            else:
                return False, "Failed to move to EN CURSO"
        else:
            return False, f"Cannot start/progress from {current_status}"
    
    elif action == "complete":
        # Complete workflow: move through all states to FINALIZADA
        result, message = advance_to_complete(ticket_key, current_status)
        return result, message
    
    else:
        return False, f"Unknown action: {action}"

def advance_to_complete(ticket_key, current_status):
    """Advance ticket directly to FINALIZADA for merge events"""
    
    # Define the shortest path to FINALIZADA
    paths_to_finalizada = {
        "1 - TO DO": ["51", "71", "111", "81", "101"],  # TO DO -> EN CURSO -> TRABAJO TERMINADO -> MEZCLADO Y PREPARADO -> EN PRUEBAS -> FINALIZADA
        "2 - EN CURSO": ["71", "111", "81", "101"],        # EN CURSO -> TRABAJO TERMINADO -> MEZCLADO Y PREPARADO -> EN PRUEBAS -> FINALIZADA
        "3 - TRABAJO TERMINADO": ["111", "81", "101"],     # TRABAJO TERMINADO -> MEZCLADO Y PREPARADO -> EN PRUEBAS -> FINALIZADA
        "4 - MEZCLADO Y PREPARADO": ["81", "101"],          # MEZCLADO Y PREPARADO -> EN PRUEBAS -> FINALIZADA
        "5 - EN PRUEBAS": ["101"]                           # EN PRUEBAS -> FINALIZADA
    }
    
    # Get the path for current status
    path = paths_to_finalizada.get(current_status)
    
    if not path:
        return False, f"No defined path to FINALIZADA from {current_status}"
    
    print(f"🔄 Following path to FINALIZADA from {current_status}")
    
    # Execute each step in the path
    for i, transition_id in enumerate(path):
        print(f"🔄 Step {i+1}: Executing transition {transition_id}")
        
        if execute_transition(ticket_key, transition_id):
            new_status = get_ticket_status(ticket_key)
            print(f"✅ Moved to: {new_status}")
        else:
            return False, f"Failed at step {i+1} with transition {transition_id}"
    
    return True, f"Successfully reached FINALIZADA from {current_status}"

def extract_ticket_from_commit(commit_message):
    """Extract ticket key from commit message using SENSIA Flow format"""
    
    # Pattern to match [RLKB-XXXX] at the end of commit message
    pattern = r'\[RLKB-(\d+)\]'
    match = re.search(pattern, commit_message)
    
    if match:
        return f"RLKB-{match.group(1)}"
    
    return None

def extract_commit_info(commit_message):
    """Extract commit type, scope, and description from SENSIA Flow format"""
    
    # Pattern to match: type(scope): description [RLKB-XXXX]
    pattern = r'^(\w+)(?:\(([^)]+)\))?:\s*([^[]+)\s*\[RLKB-\d+\]'
    match = re.match(pattern, commit_message)
    
    if match:
        commit_type = match.group(1)
        scope = match.group(2) if match.group(2) else "general"
        description = match.group(3).strip()
        
        return {
            'type': commit_type,
            'scope': scope,
            'description': description,
            'original_message': commit_message  # Add original message
        }
    
    return None

def get_commit_changes():
    """Get the changes in the current commit"""
    
    try:
        # Get current commit hash
        result = os.popen('git rev-parse HEAD').read().strip()
        if not result:
            return []
        
        commit_hash = result
        
        # Get changed files
        result = os.popen(f'git diff-tree --no-commit-id --name-only -r {commit_hash}').read()
        changed_files = result.strip().split('\n') if result.strip() else []
        
        # Get commit stats
        result = os.popen(f'git diff --stat {commit_hash}^!').read()
        stats = result.strip()
        
        return {
            'files': changed_files,
            'stats': stats
        }
        
    except Exception as e:
        print(f"Error getting commit changes: {str(e)}")
        return {
            'files': [],
            'stats': ''
        }

def add_comment_to_ticket(ticket_key, comment_body):
    """Add a comment to a Jira ticket"""
    
    url = f"https://{JIRA_DOMAIN}/rest/api/3/issue/{ticket_key}/comment"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    # Format comment as Atlassian Document
    comment_data = {
        "body": {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "paragraph",
                    "content": [
                        {
                            "type": "text",
                            "text": comment_body
                        }
                    ]
                }
            ]
        }
    }
    
    try:
        response = requests.post(url, headers=headers, auth=(JIRA_EMAIL, JIRA_TOKEN), json=comment_data)
        
        if response.status_code == 201:
            return True
        else:
            print(f"Error adding comment: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"Exception adding comment: {str(e)}")
        return False

def format_commit_comment(commit_info, changes, pipeline_event="commit", author=None, email=None, username=None, timestamp=None):
    """Format a comment for Jira based on commit information"""
    
    if not commit_info:
        return "Commit information could not be parsed."
    
    commit_type = commit_info['type']
    scope = commit_info['scope']
    description = commit_info['description']
    
    # Map commit types to human-readable actions
    type_mapping = {
        'feat': '✨ Nueva funcionalidad / Feature Implementation',
        'fix': '🐛 Corrección de error / Bug Resolution',
        'refactor': '♻️ Refactorización / Code Optimization',
        'docs': '📝 Documentación / Documentation Update',
        'style': '💅 Estilo de código / Code Style Enhancement',
        'test': '🧪 Tests / Test Implementation',
        'chore': '🔧 Mantenimiento / System Maintenance'
    }
    
    action = type_mapping.get(commit_type, f'📦 {commit_type}')
    
    # Build comment with cleaner format
    comment = f"{action} in '{scope}' module:\n\n"
    
    # Add execution details
    comment += f"📅 Execution Time / Hora de Ejecución: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    
    # Add author information if available
    if author:
        comment += f"👤 Author / Autor: {author}"
        if email:
            comment += f" ({email})"
        if username:
            comment += f" [@{username}]"
        comment += "\n"
    
    # Add pipeline link (without markdown link format)
    pipeline_url = os.environ.get('CI_PIPELINE_URL', f"https://gitlab.sensia-solutions.com/{os.environ.get('CI_PROJECT_PATH', '')}/-/pipelines/{os.environ.get('CI_PIPELINE_ID', '')}")
    comment += f"🔗 Pipeline: {pipeline_url}\n\n"
    
    # Add commit info
    comment += f"🔍 Processing commit / Procesando commit: `{commit_info['original_message']}`\n\n"
    
    # Add separator
    comment += "---\n\n"
    
    # Add file changes
    if changes and changes.get('files'):
        comment += "📁 Modified Files / Archivos Modificados:\n"
        for file in changes['files'][:10]:  # Limit to first 10 files
            comment += f"• `{file}`\n"
        
        if len(changes['files']) > 10:
            comment += f"... y {len(changes['files']) - 10} archivos más / and {len(changes['files']) - 10} more files\n"
        
        comment += "\n"
    
    # Add stats if available
    if changes and changes.get('stats'):
        comment += "📊 Statistics / Estadísticas:\n"
        comment += f"```\n{changes['stats']}\n```\n\n"
    
    # Add repository info (without markdown link format)
    project_url = f"https://gitlab.sensia-solutions.com/{os.environ.get('CI_PROJECT_PATH', '')}"
    commit_url = f"{project_url}/-/commit/{os.environ.get('CI_COMMIT_SHA', '')}"
    branch_url = f"{project_url}/-/tree/{os.environ.get('CI_COMMIT_REF_NAME', '')}"
    
    comment += "🔗 Links / Enlaces:\n"
    comment += f"• 🌐 Repository / Repositorio: {project_url}\n"
    comment += f"• 🌿 Branch / Rama: [{os.environ.get('CI_COMMIT_REF_NAME', 'main')}] - {branch_url}\n"
    comment += f"• 🔀 Commit / Commit: [{os.environ.get('CI_COMMIT_SHORT_SHA', 'N/A')}] - {commit_url}\n\n\n"
    
    # Add pipeline info footer
    comment += "🤖 Comment automatically generated by CI pipeline / Comentario generado automáticamente por el pipeline de CI"
    
    return comment

def format_status_error_comment(ticket_key, current_status):
    """Format an error comment when ticket status is not valid for pipeline"""
    
    comment = f"""❌ **PIPELINE DETENIDO** - Estado de ticket no válido

El ticket {ticket_key} se encuentra en estado '{current_status}'.

**Estados permitidos para pipeline:**
{', '.join(ACTIVE_STATUSES)}

**Estados no permitidos (terminal):**
{', '.join(TERMINAL_STATUSES)}

**Acción requerida:**
1. Mueva el ticket a un estado activo (ej: "1 - TO DO")
2. Vuelva a ejecutar el pipeline

🤖 *Validación automática del pipeline de CI*"""

    return comment

def process_trigger_event(trigger_message, author=None, email=None, username=None, timestamp=None, deploy_type=None, repository=None):
    """Process an ON-DEMAND trigger event and update Jira accordingly"""
    
    print(f"🚀 Processing trigger: {trigger_message}")
    
    # For ON-DEMAND triggers, we don't need to validate ticket status
    # Just create a comment with trigger information
    
    # Format trigger comment
    comment = format_trigger_comment(trigger_message, author, email, username, timestamp, deploy_type, repository)
    
    # Find a default ticket to comment on (could be configured or use a default)
    # For now, we'll use a general approach or look for RLKB in the trigger message
    ticket_key = extract_ticket_from_commit(trigger_message) if trigger_message else None
    
    if not ticket_key:
        # If no ticket found, we could either:
        # 1. Skip commenting
        # 2. Use a default ticket
        # 3. Create a new ticket
        # For now, we'll skip but log it
        print("⚠️ No Jira ticket found in trigger message, skipping comment")
        return True
    
    print(f"🎫 Adding trigger comment to ticket: {ticket_key}")
    
    # Add comment to ticket
    if add_comment_to_ticket(ticket_key, comment):
        print(f"✅ Trigger comment added to ticket {ticket_key}")
        return True
    else:
        print(f"❌ Failed to add trigger comment to ticket {ticket_key}")
        return False

def format_trigger_comment(trigger_message, author=None, email=None, username=None, timestamp=None, deploy_type=None, repository=None):
    """Format a comment for Jira based on trigger information"""
    
    # Build trigger comment with all deployment info
    comment = f"""🚀 ON-DEMAND Deployment Triggered / Despliegue ON-DEMAND Iniciado

📅 Execution Time / Hora de Ejecución: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    # Add author information if available
    if author:
        comment += f"👤 Triggered by / Iniciado por: {author}"
        if email:
            comment += f" ({email})"
        if username:
            comment += f" [@{username}]"
        comment += "\n"
        
        if timestamp:
            comment += f"⏰ Pipeline Timestamp / Timestamp del Pipeline: {timestamp}\n"
    
    # Add deployment type
    if deploy_type:
        deploy_type_mapping = {
            'OFFLINE_INSTALLER': '📦 Offline Installer / Instalador Offline',
            'REMOTE_DEPLOY': '🌐 Remote Deployment / Despliegue Remoto', 
            'ONLINE_INSTALLER': '📱 Online Installer / Instalador Online'
        }
        deploy_display = deploy_type_mapping.get(deploy_type, f'🏗️ {deploy_type}')
        comment += f"🏗️ Deployment Type / Tipo de Despliegue: {deploy_display}\n"
    
    # Add repository info
    if repository:
        comment += f"🌐 Repository / Repositorio: {repository}\n"
    
    # Add trigger message
    comment += f"\n📝 Trigger Message / Mensaje del Disparador: {trigger_message}\n\n"
    
    # Add pipeline info footer
    comment += "🤖 Trigger automatically generated by ON-DEMAND pipeline / Disparador generado automáticamente por pipeline ON-DEMAND"
    
    return comment

def process_commit_event(commit_message, workflow_action=None, author=None, email=None, username=None, timestamp=None):
    """Process a commit event and update Jira accordingly"""
    
    print(f"🔍 Processing commit: {commit_message}")
    
    # Extract ticket from commit
    ticket_key = extract_ticket_from_commit(commit_message)
    
    if not ticket_key:
        print("❌ No Jira ticket found in commit message")
        return False
    
    print(f"🎫 Found ticket: {ticket_key}")
    
    # Validate ticket status
    is_valid, current_status = validate_ticket_status(ticket_key)
    
    if not is_valid:
        # Add error comment to ticket
        error_comment = format_status_error_comment(ticket_key, current_status)
        add_comment_to_ticket(ticket_key, error_comment)
        print(f"❌ Pipeline stopped due to invalid ticket status")
        return False
    
    # Extract commit information
    commit_info = extract_commit_info(commit_message)
    
    if not commit_info:
        print("❌ Could not parse commit message format")
        return False
    
    print(f"📝 Commit type: {commit_info['type']}, scope: {commit_info['scope']}")
    
    # Get commit changes
    changes = get_commit_changes()
    
    # Format comment with author information
    comment = format_commit_comment(commit_info, changes, "commit", author, email, username, timestamp)
    
    # Add comment to ticket
    if add_comment_to_ticket(ticket_key, comment):
        print(f"✅ Comment added to ticket {ticket_key}")
    else:
        print(f"❌ Failed to add comment to ticket {ticket_key}")
        return False
    
    # Auto-advance workflow based on current status
    auto_action = determine_auto_workflow_action(current_status, workflow_action)
    
    if auto_action:
        print(f"🔄 Auto-advancing workflow with action: {auto_action}")
        success, message = advance_workflow(ticket_key, auto_action)
        
        if success:
            print(f"✅ Workflow advanced: {message}")
        else:
            print(f"❌ Workflow failed: {message}")
            return False
    
    # Si hay workflow_action manual pero no es reconocido, lo ignoramos silenciosamente
    elif workflow_action and workflow_action not in ["start", "progress", "complete"]:
        print(f"⚠️ Ignoring unrecognized workflow action: {workflow_action}")
        print("📝 Continuing without workflow advancement")
    
    return True

def determine_auto_workflow_action(current_status, manual_action=None):
    """Determine the appropriate workflow action based on current status"""
    
    # If manual action is specified, use it
    if manual_action:
        return manual_action
    
    # Auto-determine action based on current status for commits
    if current_status == "1 - TO DO":
        return "progress"  # Move to EN CURSO
    else:
        return None  # No auto-action for other statuses

def process_merge_event(commit_message):
    """Process a merge event and update Jira accordingly"""
    
    print(f"🚀 Processing merge: {commit_message}")
    
    # Extract ticket from commit
    ticket_key = extract_ticket_from_commit(commit_message)
    
    if not ticket_key:
        print("❌ No Jira ticket found in commit message")
        return False
    
    print(f"🎫 Found ticket: {ticket_key}")
    
    # Validate ticket status (allow merge from any active status)
    is_valid, current_status = validate_ticket_status(ticket_key)
    
    if not is_valid:
        print(f"❌ Cannot merge ticket in terminal status '{current_status}'")
        return False
    
    # Extract commit information
    commit_info = extract_commit_info(commit_message)
    
    if not commit_info:
        print("❌ Could not parse commit message format")
        return False
    
    print(f"📝 Commit type: {commit_info['type']}, scope: {commit_info['scope']}")
    
    # Get commit changes (for merge, get all changes in the branch)
    changes = get_commit_changes()
    
    # Format comment
    comment = format_commit_comment(commit_info, changes, "merge")
    
    # Add comment to ticket
    if add_comment_to_ticket(ticket_key, comment):
        print(f"✅ Merge comment added to ticket {ticket_key}")
    else:
        print(f"❌ Failed to add merge comment to ticket {ticket_key}")
        return False
    
    # Complete workflow (move to FINALIZADA)
    print(f"🔄 Moving ticket to FINALIZADA")
    success, message = advance_to_complete(ticket_key, current_status)
    
    if success:
        print(f"✅ Workflow completed: {message}")
        return True
    else:
        print(f"❌ Workflow completion failed: {message}")
        return False

def main():
    """Main function - determines action based on arguments"""
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python jira_pipeline_workflow.py commit <commit_message> [workflow_action]")
        print("  python jira_pipeline_workflow.py commit <commit_message> --author <author> --email <email> --username <username> --timestamp <timestamp>")
        print("  python jira_pipeline_workflow.py merge <commit_message>")
        print("  python jira_pipeline_workflow.py trigger <trigger_message> --author <author> --email <email> --username <username> --timestamp <timestamp> --deploy-type <deploy_type> --repository <repository>")
        print("")
        print("Workflow actions:")
        print("  start/progress - Move TO DO -> EN CURSO")
        print("  complete - Move through all states to FINALIZADA")
        print("")
        print("Examples:")
        print('  python jira_pipeline_workflow.py commit "feat(auth): implement oauth2 [RLKB-1234]"')
        print('  python jira_pipeline_workflow.py commit "feat(api): add endpoints [RLKB-5678]" progress')
        print('  python jira_pipeline_workflow.py commit "fix(bug): resolve issue [RLKB-9012]" --author "John Doe" --email "john@example.com" --username "jdoe" --timestamp "2026-03-26T11:00:00Z"')
        print('  python jira_pipeline_workflow.py merge "fix(bug): resolve issue [RLKB-9012]"')
        print('  python jira_pipeline_workflow.py trigger "ON-DEMAND deployment initiated" --author "John Doe" --email "john@example.com" --username "jdoe" --timestamp "2026-03-26T11:00:00Z" --deploy-type "OFFLINE_INSTALLER" --repository "software/web-vision/rl-dashboard"')
        print("")
        print("Valid active statuses:", ', '.join(ACTIVE_STATUSES))
        print("Terminal statuses:", ', '.join(TERMINAL_STATUSES))
        sys.exit(1)
    
    action = sys.argv[1]
    
    # Parse additional parameters
    author = None
    email = None
    username = None
    timestamp = None
    workflow_action = None
    deploy_type = None
    repository = None
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--author" and i + 1 < len(sys.argv):
            author = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--email" and i + 1 < len(sys.argv):
            email = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--username" and i + 1 < len(sys.argv):
            username = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--timestamp" and i + 1 < len(sys.argv):
            timestamp = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--deploy-type" and i + 1 < len(sys.argv):
            deploy_type = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--repository" and i + 1 < len(sys.argv):
            repository = sys.argv[i + 1]
            i += 2
        else:
            # Legacy support: positional workflow_action SOLO si no empieza con --
            if action == "commit" and workflow_action is None and not sys.argv[i].startswith("--"):
                workflow_action = sys.argv[i]
                i += 1
            else:
                # Si es un parámetro desconocido, lo ignoramos
                i += 1
    
    print(f"🤖 Jira Pipeline Integration - {action.upper()} EVENT")
    print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if author:
        print(f"👤 Author: {author} ({email})")
        print(f"🔧 Username: {username}")
        print(f"⏰ Pipeline Timestamp: {timestamp}")
    if deploy_type:
        print(f"🏗️ Deploy Type: {deploy_type}")
    if repository:
        print(f"🌐 Repository: {repository}")
    if workflow_action:
        print(f"🔄 Workflow action: {workflow_action}")
    print("-" * 50)
    
    success = False
    
    if action == "commit":
        success = process_commit_event(sys.argv[2], workflow_action, author, email, username, timestamp)
    elif action == "merge":
        success = process_merge_event(sys.argv[2])
    elif action == "trigger":
        success = process_trigger_event(sys.argv[2], author, email, username, timestamp, deploy_type, repository)
    else:
        print(f"❌ Unknown action: {action}")
        print("Valid actions: commit, merge, trigger")
        sys.exit(1)
    
    print("-" * 50)
    if success:
        print("✅ Pipeline integration completed successfully")
        sys.exit(0)
    else:
        print("❌ Pipeline integration failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
