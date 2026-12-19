# QuizCraft

QuizCraft is a beginner-friendly Python quiz app with both a terminal mode and a Flask web mode. It reuses the same quiz logic, local decks, Open Trivia Database integration, and JSON progress storage.

## Features

- Local quiz decks loaded from `decks.json`
- Multiple-choice (A–D) and typed-answer questions
- Case/spacing-insensitive answer checking
- Shuffled questions each quiz run
- Online quiz mode using Open Trivia Database (amount 5–10, easy/medium/hard)
- Graceful API error handling (no crash when offline/API fails)
- Player progress saved to `progress.json` (attempts, best score, best percentage)
- Terminal app (Week 1–3) still works
- Flask web app with session-based quiz flow
- Statistics page for saved player progress
- Pytest test suite (no real network calls)

## Technologies

- Python 3
- Flask + Jinja2
- HTML / CSS
- requests (OpenTDB API)
- pytest
- JSON file storage

## Project Structure

```text
QuizCraft/
├── app.py              # Flask web application (routes, session quiz flow)
├── main.py             # Terminal application (Week 1-3)
├── api.py              # Open Trivia Database fetch/convert logic
├── models.py           # Question, Deck, QuizSession classes
├── storage.py          # Load/save decks and player progress (JSON)
├── decks.json          # Local quiz decks
├── progress.json       # Saved player progress
├── questions.txt       # Week 1 reference file
├── requirements.txt    # Python dependencies
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── start_local.html
│   ├── online_setup.html
│   ├── play.html
│   ├── results.html
│   └── stats.html
├── static/
│   └── style.css
└── tests/
    ├── test_models.py
    └── test_app.py
```

## Installation

```bash
python -m pip install -r requirements.txt
```

## How to Run (Terminal App)

```bash
python main.py
```

## How to Run (Flask Web App)

```bash
flask --app app run
```

Then open `http://127.0.0.1:5000` in your browser.

Optional (Windows PowerShell) secret key for local dev:

```powershell
$env:QUIZCRAFT_SECRET_KEY="your-local-secret"
flask --app app run
```

If not set, the app uses a safe local development fallback key.

## How to Run Tests

```bash
python -m pytest -v
```

## Web App Routes

- `/` - Home page (local decks + online quiz + stats links)
- `/play/<deck>` - Play a local deck (one question at a time)
- `/online` - Start/play an online quiz
- `/results` - Quiz results (shown after completion)
- `/stats` - Player statistics (query by player name)

Example routes:

- `http://127.0.0.1:5000/`
- `http://127.0.0.1:5000/play/Python`
- `http://127.0.0.1:5000/online`
- `http://127.0.0.1:5000/stats?player_name=Alice`

## Notes

- Quiz state is stored in Flask session (current question, score, answers).
- Answers are submitted via POST and redirected (PRG pattern) to prevent double-submit on refresh.
- Completed quiz results are saved using the existing `storage.py` progress format.
- Online quiz API calls are mocked in tests (no real network calls during pytest).

## Screenshots

Add screenshots here (optional):

- `screenshots/home.png`
- `screenshots/quiz.png`
- `screenshots/results.png`
- `screenshots/stats.png`
