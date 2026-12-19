import json
import os

import pytest

import api
import app as app_module
import storage
from models import Deck, Question


def make_test_app(tmp_path, monkeypatch):
    decks_file = tmp_path / "decks.json"
    progress_file = tmp_path / "progress.json"

    decks_data = [
        {
            "name": "Python",
            "questions": [
                {"text": "What keyword defines a function in Python?", "answer": "def"},
                {
                    "text": "Which data type is 42?",
                    "answer": "B",
                    "choices": ["str", "int", "list", "bool"],
                },
            ],
        },
        {
            "name": "DSA",
            "questions": [
                {"text": "What is 1+1?", "answer": "2"},
            ],
        },
    ]
    decks_file.write_text(json.dumps(decks_data), encoding="utf-8")
    progress_file.write_text(json.dumps({"players": {}}), encoding="utf-8")

    monkeypatch.setattr(storage, "DECKS_FILE", str(decks_file))
    monkeypatch.setattr(storage, "PROGRESS_FILE", str(progress_file))
    # also patch module-level references used by app/main (they import functions but storage uses constants)
    monkeypatch.setattr(app_module, "load_decks", lambda filename=str(decks_file): storage.load_decks(filename))
    monkeypatch.setattr(app_module, "get_player_progress", lambda player_name, filename=str(progress_file): storage.get_player_progress(player_name, filename))
    monkeypatch.setattr(app_module, "save_result", lambda player_name, result, filename=str(progress_file): storage.save_result(player_name, result, filename))

    test_app = app_module.create_app({"TESTING": True, "SECRET_KEY": "test-secret"})
    return test_app, str(decks_file), str(progress_file)


def test_question_check_typed_answer_spacing_and_case():
    question = Question("What keyword defines a function?", "def")
    assert question.check("DEF") is True
    assert question.check("  def  ") is True
    assert question.check(" DeF ") is True
    assert question.check("function") is False


def test_question_check_mcq_answer():
    question = Question(
        "Which data type is 42?",
        "B",
        ["str", "int", "list", "bool"],
    )
    assert question.check("B") is True
    assert question.check("b") is True
    assert question.check("  b  ") is True
    assert question.check("A") is False
    assert question.check("E") is False
    assert question.check("") is False


def test_load_deck_from_file(tmp_path):
    decks_file = tmp_path / "decks.json"
    decks_file.write_text(
        json.dumps(
            [
                {
                    "name": "Python",
                    "questions": [
                        {"text": "Q1", "answer": "A1"},
                        {"text": "Q2", "answer": "B", "choices": ["x", "y", "z", "w"]},
                    ],
                }
            ]
        ),
        encoding="utf-8",
    )

    deck_data = storage.load_decks(str(decks_file))
    assert len(deck_data) == 1

    deck = Deck(deck_data[0]["name"], deck_data[0]["questions"])
    assert deck.name == "Python"
    assert len(deck.questions) == 2
    assert deck.questions[0].text == "Q1"
    assert deck.questions[1].choices == ["x", "y", "z", "w"]


def test_convert_sample_opentdb_api_response():
    sample_item = {
        "type": "multiple",
        "difficulty": "easy",
        "category": "Science: Computers",
        "question": "What does &quot;CPU&quot; stand for?",
        "correct_answer": "Central Processing Unit",
        "incorrect_answers": [
            "Central Process Unit",
            "Computer Personal Unit",
            "Central Processor Unit",
        ],
    }

    question = api.convert_api_question(sample_item)
    assert question is not None
    assert question.text == 'What does "CPU" stand for?'
    assert len(question.choices) == 4
    assert "Central Processing Unit" in question.choices
    # answer should be a letter A-D pointing to the correct choice
    assert question.answer in ["A", "B", "C", "D"]
    assert question.check(question.answer) is True
    # the displayed correct answer should include the decoded text
    assert "Central Processing Unit" in question.correct_answer_text()


def test_home_page_loads(tmp_path, monkeypatch):
    test_app, _, _ = make_test_app(tmp_path, monkeypatch)
    client = test_app.test_client()

    response = client.get("/")
    assert response.status_code == 200
    assert b"QuizCraft" in response.data
    assert b"Python" in response.data
    assert b"Online Quiz" in response.data


def test_quiz_flow_and_result_saved(tmp_path, monkeypatch):
    test_app, _, progress_file = make_test_app(tmp_path, monkeypatch)
    # make question order deterministic
    monkeypatch.setattr("models.random.shuffle", lambda x: None)
    client = test_app.test_client()

    # start quiz (GET shows start page)
    response = client.get("/play/Python")
    assert response.status_code == 200
    assert b"Start quiz" in response.data

    # post start
    response = client.post("/play/Python", data={"action": "start", "player_name": "Alice"}, follow_redirects=False)
    assert response.status_code == 302
    assert "/play/Python" in response.headers["Location"]

    # question 1 (typed)
    response = client.get("/play/Python")
    assert response.status_code == 200
    assert b"Question 1 of 2" in response.data

    response = client.post("/play/Python", data={"action": "answer", "answer": "def"}, follow_redirects=False)
    assert response.status_code == 302

    # question 2 (mcq)
    response = client.get("/play/Python")
    assert response.status_code == 200
    assert b"Question 2 of 2" in response.data

    response = client.post("/play/Python", data={"action": "answer", "answer": "B"}, follow_redirects=False)
    assert response.status_code == 302
    assert "/results" in response.headers["Location"]

    # results page
    response = client.get("/results")
    assert response.status_code == 200
    assert b"Alice" in response.data
    assert b"Python" in response.data
    assert b"2 / 2" in response.data
    assert b"100.0%" in response.data

    # verify saved progress
    saved = json.loads(open(progress_file, "r", encoding="utf-8").read())
    assert saved["players"]["Alice"]["Python"]["attempts"] == 1
    assert saved["players"]["Alice"]["Python"]["best_score"] == 2
    assert saved["players"]["Alice"]["Python"]["best_total"] == 2


def test_refresh_does_not_double_count(tmp_path, monkeypatch):
    test_app, _, progress_file = make_test_app(tmp_path, monkeypatch)
    monkeypatch.setattr("models.random.shuffle", lambda x: None)
    client = test_app.test_client()

    client.post("/play/Python", data={"action": "start", "player_name": "Bob"})
    client.get("/play/Python")

    # answer question 1
    response = client.post("/play/Python", data={"action": "answer", "answer": "def"}, follow_redirects=False)
    assert response.status_code == 302

    # "refresh" the play page (GET) should show question 2, not re-submit question 1
    response = client.get("/play/Python")
    assert response.status_code == 200
    assert b"Question 2 of 2" in response.data

    # answer question 2
    client.post("/play/Python", data={"action": "answer", "answer": "B"}, follow_redirects=False)
    client.get("/results")

    saved = json.loads(open(progress_file, "r", encoding="utf-8").read())
    assert saved["players"]["Bob"]["Python"]["attempts"] == 1
    assert saved["players"]["Bob"]["Python"]["best_score"] == 2

    # refreshing results page should not resave (results are shown once via session pop)
    response = client.get("/results", follow_redirects=False)
    assert response.status_code == 302  # redirected home because result was popped

    saved_after = json.loads(open(progress_file, "r", encoding="utf-8").read())
    assert saved_after["players"]["Bob"]["Python"]["attempts"] == 1


def test_statistics_page_displays_saved_progress(tmp_path, monkeypatch):
    test_app, _, progress_file = make_test_app(tmp_path, monkeypatch)
    # seed progress
    progress = {
        "players": {
            "Alice": {
                "Python": {
                    "attempts": 3,
                    "best_score": 4,
                    "best_total": 5,
                    "best_percentage": 80.0,
                    "last_played": "2026-01-01T00:00:00",
                }
            }
        }
    }
    with open(progress_file, "w", encoding="utf-8") as f:
        json.dump(progress, f)

    client = test_app.test_client()
    response = client.get("/stats?player_name=Alice")
    assert response.status_code == 200
    assert b"Alice" in response.data
    assert b"Python" in response.data
    assert b"3" in response.data
    assert b"4 / 5" in response.data
    assert b"80.0%" in response.data


def test_online_quiz_uses_mocked_api(tmp_path, monkeypatch):
    test_app, _, progress_file = make_test_app(tmp_path, monkeypatch)
    monkeypatch.setattr("models.random.shuffle", lambda x: None)

    sample_questions = [
        Question("Mock Q1?", "A", ["Correct", "Wrong1", "Wrong2", "Wrong3"]),
        Question("Mock Q2?", "B", ["Wrong1", "Correct", "Wrong2", "Wrong3"]),
    ]

    def fake_fetch(amount, difficulty=None):
        assert amount == 5
        assert difficulty == "easy"
        return sample_questions, ""

    # Patch where it's used
    monkeypatch.setattr(app_module, "fetch_questions", fake_fetch)

    client = test_app.test_client()

    # GET setup page
    response = client.get("/online")
    assert response.status_code == 200
    assert b"Online Quiz" in response.data

    # start online quiz
    response = client.post(
        "/online",
        data={"action": "start", "player_name": "Dana", "amount": "5", "difficulty": "easy"},
        follow_redirects=False,
    )
    assert response.status_code == 302

    # answer first question
    response = client.get("/online")
    assert response.status_code == 200
    assert b"Mock Q1?" in response.data
    response = client.post("/online", data={"action": "answer", "answer": "A"}, follow_redirects=False)
    assert response.status_code == 302

    # answer second question
    response = client.get("/online")
    assert response.status_code == 200
    assert b"Mock Q2?" in response.data
    response = client.post("/online", data={"action": "answer", "answer": "B"}, follow_redirects=False)
    assert response.status_code == 302
    assert "/results" in response.headers["Location"]

    response = client.get("/results")
    assert response.status_code == 200
    assert b"Dana" in response.data
    assert b"Online Quiz (Easy)" in response.data
    assert b"2 / 2" in response.data

    saved = json.loads(open(progress_file, "r", encoding="utf-8").read())
    assert saved["players"]["Dana"]["Online Quiz (Easy)"]["attempts"] == 1


def test_online_quiz_handles_api_error(tmp_path, monkeypatch):
    test_app, _, _ = make_test_app(tmp_path, monkeypatch)

    def fake_fetch(amount, difficulty=None):
        return None, "Could not reach the trivia service."

    monkeypatch.setattr(app_module, "fetch_questions", fake_fetch)
    client = test_app.test_client()

    response = client.post(
        "/online",
        data={"action": "start", "player_name": "Eve", "amount": "5", "difficulty": "easy"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Online quiz is not available right now" in response.data
    assert b"Could not reach the trivia service" in response.data
