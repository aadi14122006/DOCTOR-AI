from sqlalchemy.orm import Session
from datetime import date
from typing import Dict, Any, Optional
from app import crud, schemas

def save_health_entry(db: Session, user_id: int, content: str, entry_date: Optional[str] = None) -> Dict[str, Any]:
    """
    Save a new entry in the health journal.
    """
    try:
        e_date = date.fromisoformat(entry_date) if entry_date else date.today()
        entry_in = schemas.JournalEntryCreate(
            content=content,
            entry_date=e_date
        )
        entry = crud.create_journal_entry(db=db, user_id=user_id, entry=entry_in)
        return {
            "status": "success",
            "message": "Health journal entry saved successfully.",
            "entry": {
                "id": entry.id,
                "entry_date": str(entry.entry_date),
                "sentiment": entry.sentiment,
                "severity_score": entry.severity_score,
                "tags": entry.tags
            }
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to save journal entry: {str(e)}"}

def retrieve_history(db: Session, user_id: int) -> Dict[str, Any]:
    """
    Retrieve past health journal logs for review.
    """
    try:
        entries = crud.get_user_journal_entries(db=db, user_id=user_id)
        results = []
        for e in entries:
            results.append({
                "id": e.id,
                "entry_date": str(e.entry_date),
                "content": e.content,
                "sentiment": e.sentiment,
                "severity_score": e.severity_score,
                "tags": e.tags
            })
        return {
            "status": "success",
            "entries": results
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to retrieve history: {str(e)}"}

def generate_health_summary(db: Session, user_id: int) -> Dict[str, Any]:
    """
    Synthesize past journal entries and generate a health summary.
    """
    try:
        entries = crud.get_user_journal_entries(db=db, user_id=user_id)
        if not entries:
            return {
                "status": "success",
                "summary": "No journal entries found. Please log symptoms, sleep, or mood in the journal page first."
            }
            
        # Synthesize a detailed summaries package
        total_logs = len(entries)
        sentiments = [e.sentiment for e in entries if e.sentiment]
        tags = []
        for e in entries:
            if e.tags:
                tags.extend(e.tags.split(","))
        
        # Unique tags
        unique_tags = list(set([t.strip() for t in tags if t.strip()]))
        
        # Calculate avg severity
        avg_severity = sum(e.severity_score for e in entries) / total_logs
        
        # Identify main concern based on tags
        primary_sentiment = max(set(sentiments), key=sentiments.count) if sentiments else "Neutral"
        
        summary_text = (
            f"Health Summary (Generated from {total_logs} records):\n"
            f"- Primary Patient State: Generally reflecting a '{primary_sentiment}' disposition.\n"
            f"- Average Physical Severity Index: {avg_severity:.2f} / 1.0 (Low to Moderate overall distress).\n"
            f"- Documented Symptoms/Themes: {', '.join(unique_tags) if unique_tags else 'None recorded'}.\n"
            f"- Recent logs: '{entries[0].content[:120]}...' (Logged on {entries[0].entry_date})\n\n"
            f"Recommendation: Keep tracking details. Share this list of symptoms and average severity score with your health practitioner during your next scheduled visit."
        )
        
        return {
            "status": "success",
            "summary": summary_text
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to generate health summary: {str(e)}"}
