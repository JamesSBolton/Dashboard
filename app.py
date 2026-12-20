import json
import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime

import weather
import todos
import news
import calendar_events
import military_news
import journal

app = Flask(__name__)

@app.route("/")
def index():
    weather_data = weather.get_weather()
    todo_list = todos.get_todos()
    news_items = news.get_headlines()
    events, upcoming = calendar_events.get_events()
    mil_news = military_news.get_military_news()
    journal_today = journal.get_today()
    journal_recent = journal.get_recent()
    return render_template(
        "index.html",
        weather=weather_data,
        todos=todo_list,
        news=news_items,
        events=events,
        upcoming=upcoming,
        mil_news=mil_news,
        journal_today=journal_today,
        journal_recent=journal_recent,
        now=datetime.now(),
    )

# --- Poem link route ---

# --- To-do routes ---

@app.route("/todo/add", methods=["POST"])
def todo_add():
    text = request.form.get("text", "").strip()
    if text:
        todos.add_todo(text)
    return redirect(url_for("index"))

@app.route("/todo/complete/<int:todo_id>", methods=["POST"])
def todo_complete(todo_id):
    todos.complete_todo(todo_id)
    return redirect(url_for("index"))

@app.route("/todo/delete/<int:todo_id>", methods=["POST"])
def todo_delete(todo_id):
    todos.delete_todo(todo_id)
    return redirect(url_for("index"))

@app.route("/todo/edit/<int:todo_id>", methods=["POST"])
def todo_edit(todo_id):
    text = request.get_json().get("text", "").strip()
    if text:
        todos.edit_todo(todo_id, text)
    return jsonify({"ok": True})

@app.route("/todo/reorder", methods=["POST"])
def todo_reorder():
    ids = request.get_json().get("ids", [])
    todos.reorder_todos([int(i) for i in ids])
    return jsonify({"ok": True})

# --- Weather routes ---

@app.route("/weather/location", methods=["POST"])
def weather_location():
    query = request.form.get("location", "").strip()
    if query:
        try:
            weather.update_location(query)
        except ValueError as e:
            pass  # bad location — just reload with current data
    return redirect(url_for("index"))

# --- Calendar routes ---

@app.route("/calendar/delete/<event_id>", methods=["POST"])
def calendar_delete(event_id):
    calendar_events.delete_event(event_id)
    return redirect(url_for("index"))

@app.route("/calendar/add", methods=["POST"])
def calendar_add():
    title      = request.form.get("title", "").strip()
    event_date = request.form.get("date", "")
    start_time = request.form.get("start_time", "")
    end_time   = request.form.get("end_time", "")
    location   = request.form.get("location", "").strip()
    if title and event_date:
        calendar_events.create_event(title, event_date, start_time, end_time, location)
    return redirect(url_for("index"))

@app.route("/journal/save", methods=["POST"])
def journal_save():
    text = request.form.get("text", "").strip()
    journal.save_entry(text)
    return redirect(url_for("index"))

@app.route("/api/military-news")
def api_military_news():
    return jsonify(military_news.get_military_news(force=True))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(debug=False, port=port)
