# QuizCraft

QuizCraft is a beginner-friendly terminal quiz game built in Python. Week 1 used a simple text file with typed-answer questions. Week 2 adds JSON decks, Python classes, multiple-choice questions, player names, and saved progress.

## Features

- Two ready-to-play decks: Python and DSA
- At least five questions in each deck
- Typed answers and multiple-choice questions
- Typed answers ignore letter case and extra spaces
- Multiple-choice answers use A, B, C, or D
- Questions are shuffled at the start of every quiz
- Invalid menu choices, deck choices, empty names, and invalid MCQ options are handled
- Progress is saved separately for every player
- Statistics are available after closing and reopening the program
- Each deck shows number of attempts, best score, and best score percentage
- Missing JSON files are handled without crashing

## Technologies Used

- Python 3
- `json` for reading decks and saving progress
- `datetime` for recording the date and time of each quiz
- `random` for shuffling questions
- Python standard library only; no external packages are needed

## Project Structure

```
QuizCraft/
├── main.py
├── models.py
├── storage.py
├── decks.json
├── progress.json
├── questions.txt
└── README.md
```

File details:

- `main.py`: starts the program, asks for the player name, shows the menu, handles choices, and displays statistics.
- `models.py`: contains the `Question`, `Deck`, and `QuizSession` classes.
- `storage.py`: loads decks, loads progress, and saves results for the correct player.
- `decks.json`: stores the Python and DSA decks.
- `progress.json`: stores saved player progress. It is created automatically if it is missing.
- `questions.txt`: the Week 1 question file. It is kept for reference but is not used by Week 2.
- `README.md`: project documentation.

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

When a quiz finishes, the program loads the current `progress.json`, changes only the current player's deck statistics, and writes the full file back. This preserves progress for all other players.

## How to Run

Open a terminal inside the `QuizCraft` folder and run:

```
python main.py
```

If your system uses `python3`, run:

```
python3 main.py
```

## Example Menu

```
Welcome to QuizCraft!
Enter your name: Aisha

--- Main Menu ---
1. Choose deck and play quiz
2. View my stats
3. Quit
Choose an option (1-3):
```

Choosing option 1 shows the decks:

```
Available decks:
1. Python (5 questions)
2. DSA (5 questions)
Choose a deck number:
```

A multiple-choice question is displayed like this:

```
Question 2: Which data type is created by the value 42?
A) str
B) int
C) list
D) bool
Your answer (A-D):
```

Choosing option 2 from the main menu displays statistics for every deck:

```
--- My Statistics ---
Player: Aisha

Deck: Python
Number of attempts: 1
Best score: 4/5
Best score percentage: 80.0%

Deck: DSA
Number of attempts: 0
Best score: 0/0
Best score percentage: 0.0%
```

## Basic Testing Checklist

You can confirm the Week 2 features by trying these steps:

1. Start the program and leave the player name empty; it should ask again.
2. Enter an invalid menu choice such as `9`; it should ask again.
3. Play the Python deck and answer typed questions with extra spaces and different letter case.
4. Answer MCQs with A, B, C, and D; enter an invalid option such as `E` first to see the retry message.
5. Choose option 2 to view saved statistics.
6. Quit and restart the program with the same name; the statistics should still be there.
7. Restart with a different name; that player should start with zero attempts.
8. Delete `progress.json`, start the program, and view stats; the file is created again automatically.
