# QuizCraft

QuizCraft is a beginner-friendly terminal quiz game built in Python. It includes local JSON decks, saved player progress, and an optional online quiz mode powered by the Open Trivia Database.

## Features

- Two ready-to-play local decks: Python and DSA
- At least five questions in each deck
- Typed answers and multiple-choice questions
- Typed answers ignore letter case and extra spaces
- Multiple-choice answers use A, B, C, or D
- Questions are shuffled at the start of every quiz
- Invalid menu choices, deck choices, empty names, and invalid MCQ options are handled
- Progress is saved separately for every player
- Statistics are available after closing and reopening the program
- Each deck shows number of attempts, best score, and best score percentage
- Online quiz mode fetches multiple-choice questions from OpenTDB
- Online mode supports Easy, Medium, and Hard difficulty
- If the API is unavailable, the app shows a friendly message and returns to the menu
- After a successful online quiz, you can save the fetched questions as a local deck

## Technologies Used

- Python 3
- `requests` for API calls
- `json` for reading decks and saving progress
- `html` for decoding HTML entities from API questions
- `datetime` for recording the date and time of each quiz
- `random` for shuffling questions and answer choices

## Project Structure

```
QuizCraft/
├── main.py
├── models.py
├── storage.py
├── api.py
├── decks.json
├── progress.json
├── requirements.txt
├── questions.txt
└── README.md
```

File details:

- `main.py`: starts the program, shows the menu, runs local and online quizzes, and displays statistics.
- `models.py`: contains the `Question`, `Deck`, and `QuizSession` classes.
- `storage.py`: loads/saves decks and player progress.
- `api.py`: fetches and converts Open Trivia Database questions into `Question` objects.
- `decks.json`: stores local decks (and any saved online decks).
- `progress.json`: stores saved player progress. It is created automatically if missing.
- `requirements.txt`: Python dependencies (`requests`).
- `questions.txt`: the Week 1 question file, kept for reference.
- `README.md`: project documentation.

## Installation

1. Make sure Python 3 is installed.
2. Open a terminal inside the `QuizCraft` folder.
3. Install dependencies:

```
python -m pip install -r requirements.txt
```

If your system uses `python3`, run:

```
python3 -m pip install -r requirements.txt
```

## How to Run

Open a terminal inside the `QuizCraft` folder and run:

```
python main.py
```

If your system uses `python3`, run:

```
python3 main.py
```

## How to Play (Local Decks)

1. Enter your player name.
2. Choose `1. Choose deck and play quiz`.
3. Pick a local deck (Python or DSA).
4. Answer each question.
5. Your result is saved to `progress.json`.

## How to Play Online

1. Enter your player name.
2. Choose `2. Play online quiz`.
3. Enter the number of questions (5 to 10).
4. Choose a difficulty:
   - Easy
   - Medium
   - Hard
5. QuizCraft fetches questions from OpenTDB (`https://opentdb.com/api.php`) and runs them with the same quiz engine.
6. Your result is saved to `progress.json`.

### Save Online Questions as a Deck

After a successful online quiz, QuizCraft asks:

```
Would you like to save these questions as a new deck? (y/n)
```

If you choose `y`:
- Enter a deck name.
- The questions are saved into `decks.json` in the same format as existing local decks.
- The new deck appears in the local deck list next time you play (and immediately in the current session).

## Offline / API Error Fallback

If there is no internet connection, the API times out, returns an error, or returns unexpected data:
- QuizCraft shows a clear, friendly message.
- The app does not crash.
- You are returned to the main menu so you can play local decks.

## Progress Format

Progress is stored under a `players` section. Each player has separate statistics for each deck:

```
{
    "players": {
        "Aisha": {
            "Python": {
                "attempts": 2,
                "best_score": 5,
                "best_total": 5,
                "best_percentage": 100.0,
                "last_played": "2026-12-18T12:30:45.123456"
            }
        }
    }
}
```

## Basic Testing Checklist

You can confirm the main features by trying these steps:

1. Start the program and leave the player name empty; it should ask again.
2. Enter an invalid menu choice such as `9`; it should ask again.
3. Play a local deck and answer typed questions with extra spaces and different letter case.
4. Answer MCQs with A, B, C, and D; enter an invalid option such as `E` first to see the retry message.
5. Play an online quiz (5 or 10 questions) on Easy/Medium/Hard (requires internet).
6. After an online quiz, choose to save the deck and confirm it appears in option 1.
7. Disconnect internet (or simulate a timeout) and try Online Quiz; the app should show a friendly message and not crash.
8. Quit and restart the program with the same name; statistics should still be there.
9. Restart with a different name; that player should start with zero attempts.
