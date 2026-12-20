import json
import os
from datetime import datetime

JOURNAL_FILE = "journal.json"

PROMPTS = [
    "What's one thing you want to accomplish today?",
    "What are you grateful for this morning?",
    "What's been on your mind lately?",
    "What would make today a success?",
    "What's one thing you've been putting off?",
    "What energized you recently, and why?",
    "What's a problem you're currently working through?",
    "Who has had a positive impact on you lately?",
    "What do you want to learn or get better at?",
    "What's something you did well recently?",
    "What would your ideal day look like?",
    "What's a habit you want to build or break?",
    "What's been challenging you most this week?",
    "What are you looking forward to?",
    "What do you need more of in your life right now?",
    "What's a recent decision you feel good about?",
    "What drains your energy, and how can you reduce it?",
    "What's something you're proud of that no one knows about?",
    "What conversation do you need to have?",
    "What would you do if you weren't afraid?",
    "What's one small thing that would improve your daily routine?",
    "What are your priorities right now, and are your actions aligned?",
    "What did yesterday teach you?",
    "What's a goal you've been neglecting?",
    "What does success mean to you at this point in your life?",
    "What's one relationship you want to invest more in?",
    "What boundaries do you need to set or reinforce?",
    "What's something you've changed your mind about recently?",
    "What would you tell your younger self?",
    "What's your biggest distraction, and how do you manage it?",
]

def get_daily_prompt():
    day_of_year = datetime.now().timetuple().tm_yday
    return PROMPTS[day_of_year % len(PROMPTS)]

def _load():
    if os.path.exists(JOURNAL_FILE):
        try:
            with open(JOURNAL_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def _save(data):
    with open(JOURNAL_FILE, "w") as f:
        json.dump(data, f, indent=2)

def get_today():
    today = datetime.now().strftime("%Y-%m-%d")
    data = _load()
    return data.get(today, {"text": "", "prompt": get_daily_prompt()})

def save_entry(text):
    today = datetime.now().strftime("%Y-%m-%d")
    data = _load()
    data[today] = {
        "prompt": get_daily_prompt(),
        "text": text,
        "updated": datetime.now().isoformat(),
    }
    _save(data)

def get_recent(limit=7):
    data = _load()
    today = datetime.now().strftime("%Y-%m-%d")
    entries = [
        {"date": k, "prompt": v.get("prompt", ""), "text": v.get("text", ""), "updated": v.get("updated", "")}
        for k, v in sorted(data.items(), reverse=True)
        if k != today and v.get("text", "").strip()
    ]
    return entries[:limit]
