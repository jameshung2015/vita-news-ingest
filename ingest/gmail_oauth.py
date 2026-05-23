import os
import datetime
import base64
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from bs4 import BeautifulSoup

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://mail.google.com/']

GMAIL_SENDERS = [
    "dailybite@mail.beehiiv.com",
    "noreply@medium.com",
    "outrank@hello.outrank.so",
    "newsletter@investingmail.com",
    "swyx+ainews@substack.com",
    "info@podsnacks.com",
    "aivalley@mail.beehiiv.com",
    "cnbc@response.cnbc.com",
    "aifire@mail.beehiiv.com",
    "swyx@substack.com",
    "Editors.Chinese@dowjones.com"
]

def get_gmail_service():
    """Shows basic usage of the Gmail API.
    Lists the user's Gmail labels.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists('gmail_token.json'):
        creds = Credentials.from_authorized_user_file('gmail_token.json', SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                raise FileNotFoundError("Missing credentials.json. Please download it from Google Cloud Console.")
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('gmail_token.json', 'w') as token:
            token.write(creds.to_json())

    service = build('gmail', 'v1', credentials=creds)
    return service

def clean_html(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    return soup.get_text(separator="\n", strip=True)

def fetch_gmail_emails(days_back=1):
    service = get_gmail_service()
    
    # Calculate date
    date_n_days_ago = datetime.datetime.now() - datetime.timedelta(days=days_back)
    date_str = date_n_days_ago.strftime("%Y/%m/%d")
    
    senders_query = " OR ".join([f"from:{sender}" for sender in GMAIL_SENDERS])
    query = f"({senders_query}) after:{date_str}"
    
    print(f"Fetching emails with query: {query}")
    
    results = service.users().messages().list(userId='me', q=query).execute()
    messages = results.get('messages', [])

    emails_data = []

    if not messages:
        print('No messages found.')
    else:
        for message in messages:
            msg = service.users().messages().get(userId='me', id=message['id'], format='full').execute()
            
            headers = msg['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
            date_sent = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown Date')
            
            # Extract body
            body = ""
            if 'parts' in msg['payload']:
                for part in msg['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        body += base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    elif part['mimeType'] == 'text/html':
                        html_content = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                        body += clean_html(html_content)
            elif 'body' in msg['payload'] and 'data' in msg['payload']['body']:
                data = msg['payload']['body']['data']
                content = base64.urlsafe_b64decode(data).decode('utf-8')
                if msg['payload']['mimeType'] == 'text/html':
                    body += clean_html(content)
                else:
                    body += content
            
            emails_data.append({
                "id": message['id'],
                "source": "Gmail",
                "sender": sender,
                "subject": subject,
                "date": date_sent,
                "content": body[:5000] # truncate to avoid huge tokens, Antigravity will process
            })

    return emails_data

def delete_gmail_emails_by_date(date_str):
    """
    date_str format: YYYY/MM/DD
    """
    service = get_gmail_service()
    
    next_date = datetime.datetime.strptime(date_str, "%Y/%m/%d") + datetime.timedelta(days=1)
    next_date_str = next_date.strftime("%Y/%m/%d")
    
    senders_query = " OR ".join([f"from:{sender}" for sender in GMAIL_SENDERS])
    query = f"({senders_query}) after:{date_str} before:{next_date_str}"
    
    print(f"Deleting emails with query: {query}")
    
    results = service.users().messages().list(userId='me', q=query).execute()
    messages = results.get('messages', [])
    
    if not messages:
        print('No messages found to delete.')
        return 0
    
    for message in messages:
        service.users().messages().trash(userId='me', id=message['id']).execute()
        print(f"Trashed message {message['id']}")
        
    return len(messages)

if __name__ == '__main__':
    get_gmail_service()
    print("Gmail Authentication flow completed.")
