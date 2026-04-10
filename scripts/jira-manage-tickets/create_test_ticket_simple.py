#!/usr/bin/env python3
"""
Create Jira Test Ticket Script (Simplified)
Creates a test ticket for pipeline testing without epic link
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Cargar variables de entorno desde archivo .env
load_dotenv()

# Jira configuration
JIRA_TOKEN = os.getenv("JIRA_TOKEN", "")
JIRA_DOMAIN = os.getenv("JIRA_DOMAIN", "redlook.atlassian.net")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "jsanchez@sensia-solutions.com")

def create_test_ticket():
    """Create a test ticket for pipeline testing"""
    
    url = f"https://{JIRA_DOMAIN}/rest/api/3/issue"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    # Generate unique test ticket name
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ticket_name = f"Pipeline Test - {timestamp}"
    
    # Ticket data
    ticket_data = {
        "fields": {
            "project": {
                "key": "RLKB"
            },
            "summary": f"[TEST] {ticket_name}",
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": "Ticket de prueba para validar la integración del pipeline de CI/CD con Jira."
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": ""
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": "Propósito: "
                            },
                            {
                                "type": "text",
                                "text": "Validar que el script del pipeline pueda:"
                            }
                        ]
                    },
                    {
                        "type": "bulletList",
                        "content": [
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "content": [
                                            {
                                                "type": "text",
                                                "text": "Extraer el ticket del mensaje de commit"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "content": [
                                            {
                                                "type": "text",
                                                "text": "Validar que el ticket esté en estado activo"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "content": [
                                            {
                                                "type": "text",
                                                "text": "Agregar comentarios automáticos"
                                            }
                                        ]
                                    }
                                ]
                            },
                            {
                                "type": "listItem",
                                "content": [
                                    {
                                        "type": "paragraph",
                                        "content": [
                                            {
                                                "type": "text",
                                                "text": "Cambiar el estado a FINALIZADA en merge"
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": ""
                            }
                        ]
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": "Este ticket será eliminado después de las pruebas."
                            }
                        ]
                    }
                ]
            },
            "issuetype": {
                "name": "Tarea"
            },
            "priority": {
                "name": "Low"
            },
            "assignee": {
                "id": "712020:27dc25b1-e15a-428e-9860-74138abe1640"  # Your account ID
            },
            "reporter": {
                "id": "712020:27dc25b1-e15a-428e-9860-74138abe1640"  # Your account ID
            },
            "customfield_10014": "RLKB-5399"  # Epic Link field
        }
    }
    
    try:
        response = requests.post(url, headers=headers, auth=(JIRA_EMAIL, JIRA_TOKEN), json=ticket_data)
        
        if response.status_code == 201:
            result = response.json()
            ticket_key = result['key']
            print(f"✅ Test ticket created successfully!")
            print(f"   Ticket Key: {ticket_key}")
            print(f"   URL: https://{JIRA_DOMAIN}/browse/{ticket_key}")
            return ticket_key
        else:
            print(f"❌ Error creating ticket: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Exception creating ticket: {str(e)}")
        return None

def main():
    print("🎫 Creating Jira Test Ticket...")
    print("-" * 40)
    
    ticket_key = create_test_ticket()
    
    if ticket_key:
        print("-" * 40)
        print(f"✅ Ready for testing!")
        print(f"   Use this ticket key: {ticket_key}")
        print(f"   Example: python jira_pipeline_validated.py commit \"feat(test): validate pipeline integration [{ticket_key}]\"")
    else:
        print("-" * 40)
        print("❌ Failed to create test ticket")

if __name__ == "__main__":
    main()
