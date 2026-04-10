#!/usr/bin/env python3
"""
Get available transitions for a Jira ticket
"""

import requests
import json
import os
from dotenv import load_dotenv

# Cargar variables de entorno desde archivo .env
load_dotenv()

# Jira configuration
JIRA_TOKEN = os.getenv("JIRA_TOKEN", "")
JIRA_DOMAIN = os.getenv("JIRA_DOMAIN", "redlook.atlassian.net")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "jsanchez@sensia-solutions.com")

def get_ticket_transitions(ticket_key):
    """Get all available transitions for a ticket"""
    
    url = f"https://{JIRA_DOMAIN}/rest/api/3/issue/{ticket_key}/transitions"
    headers = {
        "Accept": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, auth=(JIRA_EMAIL, JIRA_TOKEN))
        
        if response.status_code == 200:
            transitions = response.json()
            print(f"Available transitions for {ticket_key}:")
            print("-" * 50)
            
            for transition in transitions.get('transitions', []):
                print(f"ID: {transition['id']}")
                print(f"Name: {transition['name']}")
                print(f"To Status: {transition['to']['name']}")
                print(f"Description: {transition.get('description', 'No description')}")
                print("-" * 30)
            
            return transitions
        else:
            print(f"Error: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"Exception: {str(e)}")
        return None

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python get_transitions.py <TICKET_KEY>")
        print("Example: python get_transitions.py RLKB-5506")
        sys.exit(1)
    
    ticket_key = sys.argv[1]
    get_ticket_transitions(ticket_key)
