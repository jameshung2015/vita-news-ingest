import json
import os
from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional

# Expected path: /home/james/infoworker/data/vita-news-ingest.json inside WSL,
# but since this runs in Docker, we will mount a volume to /data.
# Default to local ./data folder if not set
DATA_FILE = os.getenv("TRACKER_DATA_FILE", "./data/vita-news-ingest.json")

class InterestRecord(BaseModel):
    id: str
    source: str
    title: str
    url: Optional[str] = None
    clicked_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    highlight: bool = False
    category: Optional[str] = None

class DataStore(BaseModel):
    records: List[InterestRecord] = []

def _load_data() -> DataStore:
    if not os.path.exists(DATA_FILE):
        return DataStore()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return DataStore(**data)
    except Exception as e:
        print(f"Error loading data: {e}")
        return DataStore()

def _save_data(store: DataStore):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        f.write(store.model_dump_json(indent=2))

def record_interest(record: InterestRecord):
    store = _load_data()
    # Update if exists
    for idx, r in enumerate(store.records):
        if r.id == record.id:
            store.records[idx] = record
            _save_data(store)
            return
    store.records.append(record)
    _save_data(store)

def toggle_highlight(record_id: str):
    store = _load_data()
    for idx, r in enumerate(store.records):
        if r.id == record_id:
            store.records[idx].highlight = not store.records[idx].highlight
            _save_data(store)
            return store.records[idx]
    return None
