#!/usr/bin/env python3
"""
Jira Ticket Listing Script
Fetches and displays Jira tickets using API token
"""

import requests
import json
import sys
import os
from datetime import datetime
from dotenv import load_dotenv

# Cargar variables de entorno desde archivo .env
load_dotenv()

# Jira configuration
JIRA_TOKEN = os.getenv("JIRA_TOKEN", "")
JIRA_DOMAIN = os.getenv("JIRA_DOMAIN", "redlook.atlassian.net")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "jsanchez@sensia-solutions.com")

def get_jira_tickets():
    """Fetch Jira tickets assigned to the user"""
    
    # Jira API endpoint for searching issues (updated to use /search/jql)
    url = f"https://{JIRA_DOMAIN}/rest/api/3/search/jql"
    
    # Headers for authentication
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    # JQL query parameters - try getting issues from your projects
    params = {
        "jql": "project in (MYD, ELE, PQI, SP, PLS, DE, IBIS, BRIG, CSI, AT, CQC, GDP, PROYEC, RLKB, CS, RPR) ORDER BY updated DESC",
        "fields": "summary,status,priority,created,updated,reporter,issuetype,project,assignee",
        "maxResults": 50
    }
    
    try:
        # Make the API request
        response = requests.get(
            url,
            headers=headers,
            auth=(JIRA_EMAIL, JIRA_TOKEN),
            params=params
        )
        
        if response.status_code == 200:
            data = response.json()
            return data
        else:
            print(f"Error: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        return None

def display_tickets(tickets_data):
    """Display tickets in a formatted way"""
    
    if not tickets_data or 'issues' not in tickets_data:
        print("No tickets found or error occurred")
        return
    
    issues = tickets_data['issues']
    total = tickets_data.get('total', 0)
    
    print(f"\n=== JIRA TICKETS ({total} found) ===\n")
    
    for issue in issues:
        key = issue['key']
        fields = issue['fields']
        
        summary = fields.get('summary', 'No summary')
        status = fields.get('status', {}).get('name', 'No status')
        priority = fields.get('priority', {}).get('name', 'No priority')
        project = fields.get('project', {}).get('name', 'No project')
        issue_type = fields.get('issuetype', {}).get('name', 'No type')
        created = fields.get('created', '')
        updated = fields.get('updated', '')
        
        # Format dates
        if created:
            created_dt = datetime.fromisoformat(created.replace('Z', '+00:00'))
            created_str = created_dt.strftime('%Y-%m-%d %H:%M')
        else:
            created_str = 'Unknown'
            
        if updated:
            updated_dt = datetime.fromisoformat(updated.replace('Z', '+00:00'))
            updated_str = updated_dt.strftime('%Y-%m-%d %H:%M')
        else:
            updated_str = 'Unknown'
        
        print(f"📋 {key}")
        print(f"   Title: {summary}")
        print(f"   Status: {status} | Priority: {priority}")
        print(f"   Type: {issue_type} | Project: {project}")
        print(f"   Created: {created_str} | Updated: {updated_str}")
        print(f"   URL: https://{JIRA_DOMAIN}/browse/{key}")
        print("-" * 60)

def main():
    print("🔍 Fetching your Jira tickets...")
    
    tickets = get_jira_tickets()
    
    if tickets:
        display_tickets(tickets)
    else:
        print("❌ Failed to fetch tickets. Please check:")
        print("   - Your token is valid")
        print("   - Your domain and email are correct")
        print("   - You have network connectivity")

if __name__ == "__main__":
    main()
