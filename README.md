# QuizCraft

QuizCraft is a simple terminal quiz game for practicing basic Python questions. It reads questions from a text file, asks them one by one, and shows your final score.

## Features

- Loads questions from `questions.txt`
- Skips blank and badly formatted lines
- Asks a chosen number of questions in random order
- Accepts answers in any letter case and ignores extra spaces
- Shows the score, percentage, and correct answers for wrong responses
- Lets you play again

## Technologies Used

- Python 3
- Built-in `random` module
- Basic file handling, lists, dictionaries, functions, and loops

## Project Structure

```
QuizCraft/
├── main.py
├── questions.txt
└── README.md
```

## Installation Requirements

- Python 3 installed
- No extra packages needed

## How to Run

Open a terminal in the `QuizCraft` folder and run:

```
python main.py
```

## Example Output

```
Welcome to QuizCraft!

There are 12 questions available.
How many questions do you want to attempt? (1-12): 3

What is Python?
Your answer: programming language
Correct!

Which keyword defines a function?
Your answer: def
Correct!

Which function displays output on the screen?
Your answer: input
Incorrect.

--- Quiz Results ---
Questions attempted: 3
Score: 2/3
Percentage: 66.67%

Incorrect answers:
- Which function displays output on the screen?
  Correct answer: print

Play again? (y/n): n
Thanks for playing QuizCraft. Goodbye!
```
