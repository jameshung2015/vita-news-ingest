import os
from dotenv import load_dotenv
load_dotenv()
import datetime
from O365 import Account, FileSystemTokenBackend
from bs4 import BeautifulSoup

# The scopes required for fetching and deleting emails
SCOPES = ['Mail.ReadWrite', 'Mail.Read']

OUTLOOK_SENDERS = [
    "swyx+ainews@substack.com",
    "info@podsnacks.com",
    "aivalley@mail.beehiiv.com",
    "cnbc@response.cnbc.com",
    "aifire@mail.beehiiv.com",
    "swyx@substack.com",
    "Editors.Chinese@dowjones.com"
]

def get_outlook_account():
    # You must create an app in Azure AD to get client_id and client_secret
    client_id = os.getenv('OUTLOOK_CLIENT_ID')
    client_secret = os.getenv('OUTLOOK_CLIENT_SECRET', '')
    tenant_id = os.getenv('OUTLOOK_TENANT_ID')
    
    if not client_id:
        raise ValueError("Missing OUTLOOK_CLIENT_ID in environment variables.")

    credentials = client_id
    token_backend = FileSystemTokenBackend(token_path='.', token_filename='o365_token.txt')
    
    kwargs = {'credentials': credentials, 'token_backend': token_backend, 'auth_flow_type': 'public'}
    if tenant_id:
        kwargs['tenant_id'] = tenant_id
        
    account = Account(**kwargs)
    
    if not account.is_authenticated:
        # Will print a URL for the user to visit and paste the resulting URL back
        account.authenticate(scopes=SCOPES)
        
    return account

def clean_html(html_content):
    soup = BeautifulSoup(html_content, "html.parser")
    return soup.get_text(separator="\n", strip=True)

def fetch_outlook_emails(days_back=1):
    account = get_outlook_account()
    mailbox = account.mailbox()
    inbox = mailbox.inbox_folder()
    
    # Calculate date
    date_n_days_ago = datetime.datetime.now() - datetime.timedelta(days=days_back)
    
    # Construct query string
    q = mailbox.new_query().on_attribute('receivedDateTime').greater_equal(date_n_days_ago)
    
    # Unfortunately, the O365 library's query builder can be limited for complex OR queries on senders.
    # We will fetch messages from the last N days and filter by sender locally.
    
    messages = inbox.get_messages(limit=500, query=q, download_attachments=False)
    
    emails_data = []
    
    for msg in messages:
        sender_email = msg.sender.address if msg.sender else ""
        if any(sender.lower() in sender_email.lower() for sender in OUTLOOK_SENDERS):
            body_content = msg.body
            if msg.body_type == 'HTML':
                body_content = clean_html(msg.body)
            
            emails_data.append({
                "id": msg.object_id,
                "source": "Outlook",
                "sender": sender_email,
                "subject": msg.subject,
                "date": msg.received.strftime("%Y-%m-%d %H:%M:%S") if msg.received else "Unknown",
                "content": body_content[:5000] # Truncate for LLM window
            })
            
    return emails_data

def delete_outlook_emails_by_date(date_str):
    """
    date_str format: YYYY/MM/DD
    """
    account = get_outlook_account()
    mailbox = account.mailbox()
    inbox = mailbox.inbox_folder()
    
    target_date = datetime.datetime.strptime(date_str, "%Y/%m/%d")
    next_date = target_date + datetime.timedelta(days=1)
    
    q = mailbox.new_query().on_attribute('receivedDateTime').greater_equal(target_date).chain('and').on_attribute('receivedDateTime').less_equal(next_date)
    
    messages = inbox.get_messages(limit=500, query=q)
    
    deleted_count = 0
    for msg in messages:
        sender_email = msg.sender.address if msg.sender else ""
        if any(sender.lower() in sender_email.lower() for sender in OUTLOOK_SENDERS):
            msg.delete()
            print(f"Deleted Outlook message {msg.object_id}")
            deleted_count += 1
            
    return deleted_count

if __name__ == '__main__':
    # Make sure to set OUTLOOK_CLIENT_ID and OUTLOOK_CLIENT_SECRET
    get_outlook_account()
    print("Authentication flow completed.")
