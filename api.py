
import json
import os
import uuid
from pathlib import Path
from datetime import datetime

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)

app = Flask(__name__)

app.secret_key = os.environ.get(
    "QUIZCRAFT_SECRET_KEY",
    "quizcraft-development-key-change-before-deployment"
)

BASE_DIR = Path(__file__).resolve().parent
DECKS_FILE = BASE_DIR / "decks.json"
PROGRESS_FILE = BASE_DIR / "progress.json"


# =====================================
# DATA MANAGEMENT
# =====================================

def load_decks():
    if not DECKS_FILE.exists():
        return {}

    try:
        raw = json.loads(DECKS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}

    if isinstance(raw, dict) and isinstance(raw.get("decks"), dict):
        raw = raw["decks"]

    decks = {}

    if isinstance(raw, dict):
        for name, value in raw.items():
            questions = value.get("questions", []) if isinstance(value, dict) else value

            if isinstance(questions, list):
                valid = [
                    q for q in questions
                    if isinstance(q, dict) and q.get("text") and "answer" in q
                ]
                if valid:
                    decks[str(name)] = valid

    elif isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict) and item.get("name"):
                questions = item.get("questions", [])

                if isinstance(questions, list):
                    valid = [
                        q for q in questions
                        if isinstance(q, dict) and q.get("text") and "answer" in q
                    ]
                    if valid:
                        decks[str(item["name"])] = valid

    return decks


def load_progress():
    if not PROGRESS_FILE.exists():
        return {"web_results": []}

    try:
        data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))

        if isinstance(data, dict):
            if not isinstance(data.get("web_results"), list):
                data["web_results"] = []
            return data

    except (json.JSONDecodeError, OSError):
        pass

    return {"web_results": []}


def save_result(player, deck_name, score, total, answers, attempt_id):
    data = load_progress()
    results = data.setdefault("web_results", [])

    # Prevent saving the same attempt more than once.
    if any(
        item.get("attempt_id") == attempt_id
        for item in results
    ):
        return

    results.append({
        "attempt_id": attempt_id,
        "player": player,
        "deck": deck_name,
        "score": score,
        "total": total,
        "percentage": round(score / total * 100, 1) if total else 0,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "answers": answers
    })

    temporary_file = PROGRESS_FILE.with_suffix(".tmp")
    temporary_file.write_text(
        json.dumps(data, indent=4),
        encoding="utf-8"
    )
    temporary_file.replace(PROGRESS_FILE)


# =====================================
# ANSWER CHECKING
# =====================================

def normalize_answer(value):
    return " ".join(
        str(value or "").strip().casefold().split()
    )


def check_answer(question, submitted):
    answer = normalize_answer(question.get("answer", ""))
    submitted = normalize_answer(submitted)

    if not submitted:
        return False

    choices = question.get("choices") or []

    for choice in choices:
        choice = str(choice)

        if ")" in choice:
            letter, option = choice.split(")", 1)
            letter = normalize_answer(letter)
            option = normalize_answer(option)

            if submitted == letter:
                return option == answer

            if submitted == option:
                return option == answer

        elif submitted == normalize_answer(choice):
            return normalize_answer(choice) == answer

    return submitted == answer


# =====================================
# HOME DASHBOARD
# =====================================

@app.route("/")
def home():
    decks = load_decks()
    results = load_progress().get("web_results", [])

    attempts = len(results)
    best = max((r.get("percentage", 0) for r in results), default=0)
    completed = min(len(decks), 4)

    return render_template(
        "index.html",
        decks=decks,
        attempts=attempts,
        best=best,
        completed=completed,
        total_decks=len(decks)
    )


# =====================================
# START AND PLAY QUIZ
# =====================================

@app.route("/play/<path:deck_name>", methods=["GET", "POST"])
def play(deck_name):
    decks = load_decks()
    questions = decks.get(deck_name)

    if not questions:
        flash("Quiz deck not found or empty.", "error")
        return redirect(url_for("home"))

    if request.method == "GET":
        if (
            request.args.get("start") == "1"
            or session.get("active_deck") != deck_name
            or "question_index" not in session
        ):
            player_name = request.args.get("player", "").strip() or "Guest"

            session["active_deck"] = deck_name
            session["question_index"] = 0
            session["score"] = 0
            session["player"] = player_name[:30]
            session["answers"] = []
            session["result_saved"] = False
            session["attempt_id"] = str(uuid.uuid4())

        index = session.get("question_index", 0)

        if index >= len(questions):
            return redirect(url_for("result"))

    else:
        if session.get("active_deck") != deck_name:
            return redirect(url_for("home"))

        index = session.get("question_index", 0)

        if index >= len(questions):
            return redirect(url_for("result"))

        question = questions[index]
        submitted = request.form.get("answer", "").strip()
        correct = check_answer(question, submitted)

        if correct:
            session["score"] = session.get("score", 0) + 1

        answers = session.get("answers", [])
        answers.append({
            "question": question.get("text", ""),
            "submitted": submitted,
            "correct_answer": question.get("answer", ""),
            "is_correct": correct
        })

        session["answers"] = answers
        session["question_index"] = index + 1

        if session["question_index"] >= len(questions):
            return redirect(url_for("result"))

        return redirect(url_for("play", deck_name=deck_name))

    index = session.get("question_index", 0)
    question = questions[index]

    return render_template(
        "play.html",
        deck_name=deck_name,
        question=question,
        question_number=index + 1,
        total_questions=len(questions)
    )


# =====================================
# QUIZ RESULTS
# =====================================

@app.route("/result")
def result():
    deck_name = session.get("active_deck")

    if not deck_name:
        return redirect(url_for("home"))

    decks = load_decks()
    questions = decks.get(deck_name, [])

    score = session.get("score", 0)
    total = len(questions)

    if not total or session.get("question_index", 0) < total:
        return redirect(url_for("home"))

    answers = session.get("answers", [])
    attempt_id = session.get("attempt_id")

    if attempt_id and not session.get("result_saved"):
        save_result(
            session.get("player", "Guest"),
            deck_name,
            score,
            total,
            answers,
            attempt_id
        )
        session["result_saved"] = True

    return render_template(
        "result.html",
        deck_name=deck_name,
        score=score,
        total=total,
        percentage=round(score / total * 100, 1),
        answers=answers
    )


# =====================================
# STATISTICS
# =====================================

@app.route("/stats")
def stats():
    results = load_progress().get("web_results", [])
    results = list(reversed(results))

    best = max((r.get("percentage", 0) for r in results), default=0)

    player_stats = {}

    for result_item in results:
        player = result_item.get("player", "Guest")
        percentage = result_item.get("percentage", 0)

        if player not in player_stats:
            player_stats[player] = {"attempts": 0, "best": 0}

        player_stats[player]["attempts"] += 1
        player_stats[player]["best"] = max(
            player_stats[player]["best"],
            percentage
        )

    return render_template(
        "stats.html",
        results=results,
        attempts=len(results),
        best=best,
        player_stats=player_stats
    )


# =====================================
# PERMANENT ANSWER HISTORY
# =====================================

@app.route("/history")
def history():
    results = load_progress().get("web_results", [])
    results = list(reversed(results))

    return render_template(
        "history.html",
        results=results
    )


# =====================================
# RESTART
# =====================================

@app.route("/restart")
def restart():
    session.clear()
    return redirect(url_for("home"))


# =====================================
# APPLICATION ENTRY
# =====================================

if __name__ == "__main__":
    app.run(debug=True)
