#!/usr/bin/env python3
"""
Jira Ticket Details Script
Get detailed information about a specific Jira ticket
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

def get_ticket_details(ticket_key):
    """Get detailed information about a specific ticket"""
    
    url = f"https://{JIRA_DOMAIN}/rest/api/3/issue/{ticket_key}"
    headers = {
        "Accept": "application/json"
    }
    
    # Get all fields we want to see
    params = {
        "fields": "*all"
    }
    
    try:
        response = requests.get(url, headers=headers, auth=(JIRA_EMAIL, JIRA_TOKEN), params=params)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Error {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return None

def display_ticket_details(ticket_data):
    """Display ticket details in a formatted way"""
    
    if not ticket_data:
        return
    
    key = ticket_data['key']
    fields = ticket_data['fields']
    
    print(f"\n{'='*60}")
    print(f"🎫 TICKET DETAILS: {key}")
    print(f"{'='*60}")
    
    # Basic information
    print(f"\n📋 BASIC INFORMATION:")
    print(f"   Title: {fields.get('summary', 'No summary')}")
    print(f"   Status: {fields.get('status', {}).get('name', 'No status')}")
    print(f"   Priority: {fields.get('priority', {}).get('name', 'No priority')}")
    print(f"   Type: {fields.get('issuetype', {}).get('name', 'No type')}")
    print(f"   Project: {fields.get('project', {}).get('name', 'No project')} ({fields.get('project', {}).get('key', 'N/A')})")
    
    # People
    print(f"\n👥 PEOPLE:")
    print(f"   Reporter: {fields.get('reporter', {}).get('displayName', 'No reporter')}")
    print(f"   Assignee: {fields.get('assignee', {}).get('displayName', 'Unassigned')}")
    
    # Dates
    created = fields.get('created', '')
    updated = fields.get('updated', '')
    duedate = fields.get('duedate', '')
    
    print(f"\n📅 DATES:")
    if created:
        created_dt = datetime.fromisoformat(created.replace('Z', '+00:00'))
        print(f"   Created: {created_dt.strftime('%Y-%m-%d %H:%M:%S')}")
    if updated:
        updated_dt = datetime.fromisoformat(updated.replace('Z', '+00:00'))
        print(f"   Updated: {updated_dt.strftime('%Y-%m-%d %H:%M:%S')}")
    if duedate:
        print(f"   Due: {duedate}")
    else:
        print(f"   Due: No due date")
    
    # Description
    description = fields.get('description', 'No description')
    print(f"\n📝 DESCRIPTION:")
    if description and description != 'No description':
        # Simple text formatting for description
        if isinstance(description, dict) and 'content' in description:
            # Handle Atlassian Document Format
            def format_atlassian_doc(content):
                text = ""
                for item in content:
                    if item.get('type') == 'paragraph':
                        for text_item in item.get('content', []):
                            if text_item.get('type') == 'text':
                                text += text_item.get('text', '')
                        text += "\n"
                    elif item.get('type') == 'bulletList':
                        for item in item.get('content', []):
                            text += "• "
                            for text_item in item.get('content', []):
                                if text_item.get('type') == 'paragraph':
                                    for text_item2 in text_item.get('content', []):
                                        if text_item2.get('type') == 'text':
                                            text += text_item2.get('text', '')
                            text += "\n"
                    elif item.get('type') == 'heading':
                        level = item.get('attrs', {}).get('level', 1)
                        text += "\n" + "#" * level + " "
                        for text_item in item.get('content', []):
                            if text_item.get('type') == 'text':
                                text += text_item.get('text', '')
                        text += "\n"
                return text.strip()
            
            description_text = format_atlassian_doc(description.get('content', []))
            print(f"   {description_text}")
        else:
            print(f"   {description}")
    else:
        print("   No description")
    
    # Labels
    labels = fields.get('labels', [])
    if labels:
        print(f"\n🏷️  LABELS:")
        for label in labels:
            print(f"   • {label}")
    
    # Components
    components = fields.get('components', [])
    if components:
        print(f"\n🧩 COMPONENTS:")
        for component in components:
            print(f"   • {component.get('name', 'Unknown')}")
    
    # Fix versions
    fix_versions = fields.get('fixVersions', [])
    if fix_versions:
        print(f"\n🎯 FIX VERSIONS:")
        for version in fix_versions:
            print(f"   • {version.get('name', 'Unknown')}")
    
    # Comments
    comments = fields.get('comment', {}).get('comments', [])
    if comments:
        print(f"\n💬 COMMENTS ({len(comments)}):")
        for i, comment in enumerate(comments[-5:], 1):  # Show last 5 comments
            author = comment.get('author', {}).get('displayName', 'Unknown')
            created = comment.get('created', '')
            body = comment.get('body', '')
            
            if created:
                created_dt = datetime.fromisoformat(created.replace('Z', '+00:00'))
                created_str = created_dt.strftime('%Y-%m-%d %H:%M')
            else:
                created_str = 'Unknown'
            
            print(f"\n   Comment {i} - {author} ({created_str}):")
            if isinstance(body, dict) and 'content' in body:
                # Handle Atlassian Document Format for comments
                def format_comment(content):
                    text = ""
                    for item in content:
                        if item.get('type') == 'paragraph':
                            for text_item in item.get('content', []):
                                if text_item.get('type') == 'text':
                                    text += text_item.get('text', '')
                            text += " "
                    return text.strip()
                
                comment_text = format_comment(body.get('content', []))
                print(f"      {comment_text}")
            else:
                print(f"      {body}")
    
    # URL
    print(f"\n🔗 URL: https://{JIRA_DOMAIN}/browse/{key}")
    print(f"{'='*60}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python ticket_details.py <TICKET_KEY>")
        print("Example: python ticket_details.py RLKB-5506")
        sys.exit(1)
    
    ticket_key = sys.argv[1].upper()
    print(f"🔍 Getting details for ticket: {ticket_key}")
    
    ticket_data = get_ticket_details(ticket_key)
    
    if ticket_data:
        display_ticket_details(ticket_data)
    else:
        print(f"❌ Could not retrieve ticket {ticket_key}")
        print("Please check:")
        print("   - The ticket key is correct")
        print("   - You have access to this ticket")
        print("   - Your token is valid")

if __name__ == "__main__":
    main()
