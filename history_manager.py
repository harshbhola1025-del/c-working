"""
history_manager.py
------------------
Local history logging and persistence for QR generation and scanning.
Stores entries in a local JSON file (history.json) with support for:
- Logging generations (type, preview, timestamp, encrypted flag)
- Logging scans (source, content, timestamp, encrypted flag)
- Filtering and searching history
- Clearing history
- Exporting history to CSV
"""

import os
import json
import csv
import time
from typing import List, Dict, Optional

HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")


def _load_raw_history() -> List[Dict]:
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save_raw_history(entries: List[Dict]) -> None:
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Warning: Could not save history: {e}")


def log_event(action: str, content: str, content_type: str = "text", encrypted: bool = False, extra: Optional[Dict] = None) -> Dict:
    """
    Log a generate or scan event.
    Args:
        action: 'generate' or 'scan'
        content: Plaintext or preview of content
        content_type: 'text', 'url', 'wifi', 'vcard', etc.
        encrypted: True if encrypted payload
        extra: Additional metadata (e.g. filename, camera index)
    """
    history = _load_raw_history()
    entry = {
        "id": int(time.time() * 1000),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "action": action.lower(),
        "content_type": content_type,
        "content": content,
        "encrypted": bool(encrypted),
        "extra": extra or {}
    }
    history.insert(0, entry)  # Prepend newest
    if len(history) > 500:  # Keep last 500 items
        history = history[:500]
    _save_raw_history(history)
    return entry


def get_history(action_filter: Optional[str] = None, search_query: Optional[str] = None) -> List[Dict]:
    """
    Retrieve history entries with optional filters.
    """
    entries = _load_raw_history()
    if action_filter and action_filter != "all":
        entries = [e for e in entries if e.get("action") == action_filter.lower()]
    if search_query:
        q = search_query.lower()
        entries = [e for e in entries if q in e.get("content", "").lower() or q in e.get("content_type", "").lower()]
    return entries


def clear_history() -> None:
    """Wipe all recorded history."""
    _save_raw_history([])


def export_history_to_csv(filepath: str) -> bool:
    """Export the recorded history to a CSV file."""
    entries = _load_raw_history()
    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Timestamp", "Action", "Type", "Encrypted", "Content"])
            for e in entries:
                writer.writerow([
                    e.get("id"),
                    e.get("timestamp"),
                    e.get("action"),
                    e.get("content_type"),
                    "Yes" if e.get("encrypted") else "No",
                    e.get("content")
                ])
        return True
    except Exception as e:
        print(f"Error exporting history to CSV: {e}")
        return False
