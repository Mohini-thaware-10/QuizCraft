import os
from datetime import datetime

from flask import Flask, redirect, render_template, request, session, url_for

from api import fetch_questions
from models import Deck
from storage import get_player_progress, load_decks, save_result


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("QUIZCRAFT_SECRET_KEY", "dev-quizcraft-secret-key")
    if test_config:
        app.config.update(test_config)

    def get_decks():
        deck_data = load_decks()
        decks = []
        for data in deck_data:
            if not isinstance(data, dict):
                continue
            name = str(data.get("name", "")).strip()
            questions = data.get("questions")
            if not name or not isinstance(questions, list):
                continue
            deck = Deck(name, questions)
            if deck.questions:
                decks.append(deck)
        return decks

    def get_quiz_state():
        state = session.get("quiz_state")
        if not isinstance(state, dict):
            return None
        return state

    def save_quiz_state(state):
        session["quiz_state"] = state
        session.modified = True

    def clear_quiz_state():
        session.pop("quiz_state", None)

    def question_to_state(question):
        return {
            "text": question.text,
            "answer": question.answer,
            "choices": list(question.choices),
        }

    def build_quiz_state(deck_name, questions, mode, player_name, difficulty=""):
        return {
            "mode": mode,
            "deck_name": deck_name,
            "player_name": " ".join(str(player_name).split()) or "Player",
            "difficulty": difficulty,
            "questions": [question_to_state(q) for q in questions],
            "current_index": 0,
            "score": 0,
            "answers": [],
        }

    def current_question(state):
        index = state.get("current_index", 0)
        questions = state.get("questions", [])
        if not isinstance(index, int) or index < 0 or index >= len(questions):
            return None
        question = questions[index]
        if not isinstance(question, dict):
            return None
        return question

    def check_answer(question, user_answer):
        from models import Question

        q = Question(question.get("text", ""), question.get("answer", ""), question.get("choices", []))
        return q.check(user_answer)

    def correct_answer_text(question):
        from models import Question

        q = Question(question.get("text", ""), question.get("answer", ""), question.get("choices", []))
        return q.correct_answer_text()

    def finish_quiz(state):
        total = len(state.get("questions", []))
        score = int(state.get("score", 0))
        percentage = 0.0
        if total > 0:
            percentage = (score / total) * 100

        result = {
            "deck": state.get("deck_name", "Quiz"),
            "score": score,
            "total": total,
            "date": datetime.now().isoformat(),
        }
        player_name = state.get("player_name", "Player")
        saved = save_result(player_name, result)

        incorrect = []
        for item in state.get("answers", []):
            if not item.get("is_correct"):
                incorrect.append({
                    "text": item.get("text", ""),
                    "your_answer": item.get("your_answer", ""),
                    "correct_answer": item.get("correct_answer", ""),
                })

        session["last_result"] = {
            "player_name": player_name,
            "deck_name": result["deck"],
            "score": score,
            "total": total,
            "percentage": round(percentage, 2),
            "incorrect": incorrect,
            "saved": saved,
        }
        clear_quiz_state()
        session.modified = True

    @app.context_processor
    def inject_globals():
        return {"current_year": datetime.now().year}

    @app.route("/")
    def index():
        decks = get_decks()
        clear_quiz_state()
        total_questions = sum(len(deck.questions) for deck in decks)
        return render_template("index.html", decks=decks, total_questions=total_questions)

    @app.route("/play/<deck_name>", methods=["GET", "POST"])
    def play_deck(deck_name):
        state = get_quiz_state()

        if request.method == "POST":
            action = request.form.get("action", "answer")

            if action == "start":
                player_name = request.form.get("player_name", "Player").strip() or "Player"
                decks = get_decks()
                selected = None
                for deck in decks:
                    if deck.name == deck_name:
                        selected = deck
                        break
                if selected is None:
                    return render_template("index.html", decks=decks, total_questions=sum(len(d.questions) for d in decks), error="Deck not found."), 404
                state = build_quiz_state(selected.name, list(selected.questions), "local", player_name)
                save_quiz_state(state)
                return redirect(url_for("play_deck", deck_name=deck_name))

            # answer submission
            if not state or state.get("mode") != "local" or state.get("deck_name") != deck_name:
                return redirect(url_for("index"))

            question = current_question(state)
            if question is None:
                finish_quiz(state)
                return redirect(url_for("results"))

            user_answer = request.form.get("answer", "").strip()
            if not user_answer:
                error = "Please enter an answer." if not question.get("choices") else "Please select an answer."
                return render_template(
                    "play.html",
                    state=state,
                    question=question,
                    question_number=state.get("current_index", 0) + 1,
                    total=len(state.get("questions", [])),
                    error=error,
                    form_action=url_for("play_deck", deck_name=deck_name),
                )

            is_correct = check_answer(question, user_answer)
            if is_correct:
                state["score"] = int(state.get("score", 0)) + 1

            answers = state.get("answers", [])
            answers.append({
                "text": question.get("text", ""),
                "your_answer": user_answer,
                "correct_answer": correct_answer_text(question),
                "is_correct": is_correct,
            })
            state["answers"] = answers
            state["current_index"] = int(state.get("current_index", 0)) + 1
            save_quiz_state(state)

            if state["current_index"] >= len(state.get("questions", [])):
                finish_quiz(state)
                return redirect(url_for("results"))

            return redirect(url_for("play_deck", deck_name=deck_name))

        # GET
        if not state or state.get("mode") != "local" or state.get("deck_name") != deck_name:
            decks = get_decks()
            selected = None
            for deck in decks:
                if deck.name == deck_name:
                    selected = deck
                    break
            if selected is None:
                return render_template("index.html", decks=decks, total_questions=sum(len(d.questions) for d in decks), error="Deck not found."), 404
            # show start confirmation / ask for name
            return render_template("start_local.html", deck=selected)

        question = current_question(state)
        if question is None:
            finish_quiz(state)
            return redirect(url_for("results"))

        return render_template(
            "play.html",
            state=state,
            question=question,
            question_number=state.get("current_index", 0) + 1,
            total=len(state.get("questions", [])),
            error="",
            form_action=url_for("play_deck", deck_name=deck_name),
        )

    @app.route("/online", methods=["GET", "POST"])
    def online():
        if request.method == "POST":
            action = request.form.get("action", "start")

            if action == "answer":
                state = get_quiz_state()
                if not state or state.get("mode") != "online":
                    return redirect(url_for("online"))

                question = current_question(state)
                if question is None:
                    finish_quiz(state)
                    return redirect(url_for("results"))

                user_answer = request.form.get("answer", "").strip()
                if not user_answer:
                    error = "Please enter an answer." if not question.get("choices") else "Please select an answer."
                    return render_template(
                        "play.html",
                        state=state,
                        question=question,
                        question_number=state.get("current_index", 0) + 1,
                        total=len(state.get("questions", [])),
                        error=error,
                        form_action=url_for("online"),
                    )

                is_correct = check_answer(question, user_answer)
                if is_correct:
                    state["score"] = int(state.get("score", 0)) + 1

                answers = state.get("answers", [])
                answers.append({
                    "text": question.get("text", ""),
                    "your_answer": user_answer,
                    "correct_answer": correct_answer_text(question),
                    "is_correct": is_correct,
                })
                state["answers"] = answers
                state["current_index"] = int(state.get("current_index", 0)) + 1
                save_quiz_state(state)

                if state["current_index"] >= len(state.get("questions", [])):
                    finish_quiz(state)
                    return redirect(url_for("results"))

                return redirect(url_for("online"))

            # start a new online quiz
            player_name = request.form.get("player_name", "Player").strip() or "Player"
            amount_raw = request.form.get("amount", "5").strip()
            difficulty = request.form.get("difficulty", "easy").strip().lower()

            if not amount_raw.isdigit():
                return render_template("online_setup.html", error="Please choose a number of questions from 5 to 10.", player_name=player_name)
            amount = int(amount_raw)
            if amount < 5 or amount > 10:
                return render_template("online_setup.html", error="Please choose a number of questions from 5 to 10.", player_name=player_name)
            if difficulty not in ("easy", "medium", "hard"):
                return render_template("online_setup.html", error="Please choose a valid difficulty.", player_name=player_name)

            questions, error_message = fetch_questions(amount, difficulty)
            if error_message:
                return render_template("online_setup.html", error="Online quiz is not available right now. " + error_message, player_name=player_name)

            deck_name = "Online Quiz (" + difficulty.capitalize() + ")"
            deck = Deck(deck_name, questions)
            if not deck.questions:
                return render_template("online_setup.html", error="No valid online questions were available. Please try again.", player_name=player_name)

            state = build_quiz_state(deck.name, list(deck.questions), "online", player_name, difficulty=difficulty)
            save_quiz_state(state)
            return redirect(url_for("online"))

        # GET
        state = get_quiz_state()
        if state and state.get("mode") == "online":
            question = current_question(state)
            if question is None:
                finish_quiz(state)
                return redirect(url_for("results"))
            return render_template(
                "play.html",
                state=state,
                question=question,
                question_number=state.get("current_index", 0) + 1,
                total=len(state.get("questions", [])),
                error="",
                form_action=url_for("online"),
            )

        return render_template("online_setup.html", error="", player_name="")

    @app.route("/results")
    def results():
        result = session.pop("last_result", None)
        session.modified = True
        if not isinstance(result, dict):
            return redirect(url_for("index"))
        return render_template("results.html", result=result)

    @app.route("/stats")
    def stats():
        player_name = request.args.get("player_name", "").strip()
        decks = get_decks()
        rows = []
        summary = {
            "total_attempts": 0,
            "best_percentage": 0.0,
            "average_percentage": 0.0,
            "decks_played": 0,
        }
        if player_name:
            player_progress = get_player_progress(player_name)
            percentages = []
            for deck in decks:
                stats_data = player_progress.get(deck.name, {})
                if not isinstance(stats_data, dict):
                    stats_data = {}
                attempts = int(stats_data.get("attempts", 0) or 0)
                best_score = int(stats_data.get("best_score", 0) or 0)
                best_total = int(stats_data.get("best_total", 0) or 0)
                best_percentage = float(stats_data.get("best_percentage", 0.0) or 0.0)
                row = {
                    "deck_name": deck.name,
                    "attempts": attempts,
                    "best_score": best_score,
                    "best_total": best_total,
                    "best_percentage": round(best_percentage, 2),
                }
                rows.append(row)
                summary["total_attempts"] += attempts
                if attempts > 0:
                    summary["decks_played"] += 1
                    percentages.append(best_percentage)
                if best_percentage > summary["best_percentage"]:
                    summary["best_percentage"] = round(best_percentage, 2)
            if percentages:
                summary["average_percentage"] = round(sum(percentages) / len(percentages), 2)
        return render_template("stats.html", player_name=player_name, rows=rows, decks=decks, summary=summary)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
