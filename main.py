import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from storage.tracker import InterestRecord, record_interest, toggle_highlight
from ingest.gmail_oauth import fetch_gmail_emails, delete_gmail_emails_by_date
from ingest.outlook_oauth import fetch_outlook_emails, delete_outlook_emails_by_date

app = FastAPI(title="Daily Mail Ingest API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DeleteRequest(BaseModel):
    date: str # YYYY/MM/DD format

@app.post("/api/track")
def track_interest(record: InterestRecord):
    """
    Track a click on a news item.
    """
    record_interest(record)
    return {"status": "success", "message": "Interest recorded"}

@app.post("/api/highlight/{record_id}")
def highlight_item(record_id: str):
    """
    Toggle highlight status of a recorded item.
    """
    result = toggle_highlight(record_id)
    if result:
        return {"status": "success", "record": result}
    raise HTTPException(status_code=404, detail="Record not found")

@app.post("/api/delete-emails")
def delete_emails(req: DeleteRequest):
    """
    Delete emails from Gmail and Outlook for the specified date.
    """
    deleted_gmail = 0
    deleted_outlook = 0
    errors = []
    
    try:
        deleted_gmail = delete_gmail_emails_by_date(req.date)
    except Exception as e:
        errors.append(f"Gmail delete failed: {str(e)}")
        
    try:
        deleted_outlook = delete_outlook_emails_by_date(req.date)
    except Exception as e:
        errors.append(f"Outlook delete failed: {str(e)}")
        
    if errors:
        return {"status": "partial_success", "deleted_gmail": deleted_gmail, "deleted_outlook": deleted_outlook, "errors": errors}
        
    return {"status": "success", "deleted_gmail": deleted_gmail, "deleted_outlook": deleted_outlook}

@app.get("/api/fetch-raw")
def fetch_raw_emails(days_back: int = 1):
    """
    Fetch emails and save to a local JSON file for Antigravity to process.
    """
    emails = []
    
    try:
        emails.extend(fetch_gmail_emails(days_back=days_back))
    except Exception as e:
        print(f"Gmail fetch error: {e}")
        
    try:
        emails.extend(fetch_outlook_emails(days_back=days_back))
    except Exception as e:
        print(f"Outlook fetch error: {e}")
        
    # Save to local cache
    os.makedirs("./data", exist_ok=True)
    cache_file = "./data/raw_emails.json"
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(emails, f, ensure_ascii=False, indent=2)
        
    return {"status": "success", "message": f"Fetched {len(emails)} emails", "cache_file": cache_file}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
