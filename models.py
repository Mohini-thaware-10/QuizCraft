from datetime import datetime
import random


CHOICE_LETTERS = ("A", "B", "C", "D")


def clean_text(value):
    if value is None:
        return ""
    return " ".join(str(value).split())


class Question:
    def __init__(self, text, answer, choices=None):
        self.text = clean_text(text)
        self.answer = clean_text(answer)
        self.choices = []

        if isinstance(choices, (list, tuple)):
            for choice in choices:
                cleaned_choice = clean_text(choice)
                if cleaned_choice:
                    self.choices.append(cleaned_choice)

    def check(self, answer):
        given_answer = clean_text(answer)

        if not given_answer:
            return False

        if not self.choices:
            return given_answer.lower() == self.answer.lower()

        given_letter = given_answer.upper()
        if len(given_letter) != 1 or given_letter not in CHOICE_LETTERS:
            return False

        choice_index = CHOICE_LETTERS.index(given_letter)
        if choice_index >= len(self.choices):
            return False

        correct_answer = self.answer.upper()
        if len(correct_answer) == 1 and correct_answer in CHOICE_LETTERS:
            return given_letter == correct_answer

        return self.choices[choice_index].lower() == self.answer.lower()

    def correct_answer_text(self):
        if not self.choices:
            return self.answer

        correct_answer = self.answer.upper()
        if len(correct_answer) == 1 and correct_answer in CHOICE_LETTERS:
            choice_index = CHOICE_LETTERS.index(correct_answer)
            if choice_index < len(self.choices):
                return correct_answer + ") " + self.choices[choice_index]

        return self.answer


class Deck:
    def __init__(self, name, questions_data):
        self.name = clean_text(name)
        self.questions = []

        if not isinstance(questions_data, (list, tuple)):
            return

        for question_data in questions_data:
            if isinstance(question_data, Question):
                self.questions.append(question_data)
                continue

            if not isinstance(question_data, dict):
                continue

            text = clean_text(question_data.get("text"))
            answer = clean_text(question_data.get("answer"))

            if not text or not answer:
                continue

            choices = question_data.get("choices")
            if not isinstance(choices, (list, tuple)):
                choices = []

            self.questions.append(Question(text, answer, choices))


class QuizSession:
    def __init__(self, deck):
        self.deck = deck
        self.score = 0
        self.total = 0

    def run(self):
        questions = list(self.deck.questions)
        random.shuffle(questions)

        self.score = 0
        self.total = len(questions)
        incorrect_questions = []

        if self.total == 0:
            print("This deck has no questions.")

        for question_number, question in enumerate(questions, start=1):
            print("\nQuestion " + str(question_number) + ": " + question.text)

            if question.choices:
                answer = self.ask_multiple_choice(question)
            else:
                answer = self.ask_typed_answer()

            if question.check(answer):
                print("Correct!")
                self.score += 1
            else:
                print("Incorrect. Correct answer: " + question.correct_answer_text())
                incorrect_questions.append(question)

        percentage = 0.0
        if self.total > 0:
            percentage = (self.score / self.total) * 100

        print("\n--- Quiz Results ---")
        print("Deck: " + self.deck.name)
        print("Score: " + str(self.score) + "/" + str(self.total))
        print("Percentage: " + str(round(percentage, 2)) + "%")

        if incorrect_questions:
            print("\nReview these questions:")
            for question in incorrect_questions:
                print("- " + question.text)
                print("  Correct answer: " + question.correct_answer_text())

        return {
            "deck": self.deck.name,
            "score": self.score,
            "total": self.total,
            "date": datetime.now().isoformat(),
        }

    def play(self):
        return self.run()

    def ask_multiple_choice(self, question):
        valid_letters = CHOICE_LETTERS[: len(question.choices)]

        for letter, choice in zip(valid_letters, question.choices):
            print(letter + ") " + choice)

        while True:
            answer = input("Your answer (A-D): ").strip().upper()
            if answer in valid_letters:
                return answer
            print("Invalid option. Please enter A, B, C, or D.")

    def ask_typed_answer(self):
        answer = input("Your answer: ").strip()

        while not answer:
            print("Please enter an answer.")
            answer = input("Your answer: ").strip()

        return answer
