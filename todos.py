import json
import os
from datetime import datetime

TODOS_FILE = "todos.json"

def _load():
    if not os.path.exists(TODOS_FILE):
        return []
    with open(TODOS_FILE) as f:
        return json.load(f)

def _save(items):
    with open(TODOS_FILE, "w") as f:
        json.dump(items, f, indent=2)

def get_todos():
    return _load()

def add_todo(text):
    items = _load()
    new_id = max((i["id"] for i in items), default=0) + 1
    items.append({
        "id": new_id,
        "text": text,
        "done": False,
        "created": datetime.now().isoformat(),
    })
    _save(items)

def complete_todo(todo_id):
    items = _load()
    for item in items:
        if item["id"] == todo_id:
            item["done"] = True
    _save(items)

def delete_todo(todo_id):
    items = _load()
    items = [i for i in items if i["id"] != todo_id]
    _save(items)

def edit_todo(todo_id, text):
    items = _load()
    for item in items:
        if item["id"] == todo_id:
            item["text"] = text
    _save(items)

def reorder_todos(ordered_ids):
    items = _load()
    lookup = {i["id"]: i for i in items}
    reordered = [lookup[id] for id in ordered_ids if id in lookup]
    _save(reordered)
