
import json
import app as quizcraft
from api import convert_api_questions


def test_answer_checking_with_spacing_and_case():
    question = {
        "text": "What is Python?",
        "answer": "Programming Language"
    }

    assert quizcraft.check_answer(
        question, "  programming   LANGUAGE  "
    ) is True

    assert quizcraft.check_answer(
        question, "wrong answer"
    ) is False


def test_multiple_choice_answer_checking():
    question = {
        "text": "Which is the correct answer?",
        "answer": "New Delhi",
        "choices": [
            "A) Mumbai",
            "B) New Delhi",
            "C) Chennai",
            "D) Kolkata"
        ]
    }

    assert quizcraft.check_answer(question, "B") is True
    assert quizcraft.check_answer(question, "New Delhi") is True
    assert quizcraft.check_answer(question, "A") is False


def test_load_decks(tmp_path, monkeypatch):
    sample_decks = {
        "Python Basics": [
            {
                "text": "Which keyword defines a function?",
                "answer": "def",
                "choices": ["A) def", "B) function"]
            }
        ]
    }

    test_file = tmp_path / "decks.json"

    test_file.write_text(
        json.dumps(sample_decks),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        quizcraft, "DECKS_FILE", test_file
    )

    decks = quizcraft.load_decks()

    assert "Python Basics" in decks
    assert len(decks["Python Basics"]) == 1
    assert decks["Python Basics"][0]["answer"] == "def"


def test_api_json_conversion():
    sample_api_data = {
        "response_code": 0,
        "results": [
            {
                "type": "multiple",
                "question": "Which planet is known as the Red Planet?",
                "correct_answer": "Mars",
                "incorrect_answers": [
                    "Venus",
                    "Jupiter",
                    "Saturn"
                ]
            }
        ]
    }

    questions = convert_api_questions(sample_api_data)

    assert len(questions) == 1
    assert questions[0]["text"] == (
        "Which planet is known as the Red Planet?"
    )
    assert questions[0]["answer"] == "Mars"
    assert len(questions[0]["choices"]) == 4
    assert "Mars" in questions[0]["choices"][3]
