import random


def load_questions(path):
    questions = []

    try:
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if line == "":
                    continue

                parts = line.split("|")

                if len(parts) != 2:
                    print("Skipping invalid line: " + line)
                    continue

                question = parts[0].strip()
                answer = parts[1].strip()

                if question == "" or answer == "":
                    print("Skipping invalid line: " + line)
                    continue

                new_question = {"question": question, "answer": answer}
                questions.append(new_question)
    except FileNotFoundError:
        print("Error: Could not find the file " + path + ".")

    return questions


def ask_question(q):
    print("\n" + q["question"])
    user_answer = input("Your answer: ")

    if user_answer.strip().lower() == q["answer"].strip().lower():
        print("Correct!")
        return True

    print("Incorrect.")
    return False


def play_quiz(questions):
    random.shuffle(questions)
    total_questions = len(questions)

    print("\nThere are " + str(total_questions) + " questions available.")

    while True:
        entered_number = input(
            "How many questions do you want to attempt? (1-" + str(total_questions) + "): "
        ).strip()

        if entered_number.isdigit():
            number_to_ask = int(entered_number)
            if 1 <= number_to_ask <= total_questions:
                break

        print("Please enter a whole number between 1 and " + str(total_questions) + ".")

    score = 0
    incorrect_questions = []

    for question in questions[:number_to_ask]:
        if ask_question(question):
            score = score + 1
        else:
            incorrect_questions.append(question)

    percentage = (score / number_to_ask) * 100

    print("\n--- Quiz Results ---")
    print("Questions attempted: " + str(number_to_ask))
    print("Score: " + str(score) + "/" + str(number_to_ask))
    print("Percentage: " + str(round(percentage, 2)) + "%")

    if len(incorrect_questions) == 0:
        print("Great job! All answers were correct.")
    else:
        print("\nIncorrect answers:")
        for question in incorrect_questions:
            print("- " + question["question"])
            print("  Correct answer: " + question["answer"])


def main():
    print("Welcome to QuizCraft!")

    while True:
        questions = load_questions("questions.txt")

        if len(questions) == 0:
            break

        play_quiz(questions)

        play_again = input("\nPlay again? (y/n): ").strip().lower()

        while play_again != "y" and play_again != "n":
            print("Please enter y or n.")
            play_again = input("Play again? (y/n): ").strip().lower()

        if play_again == "n":
            break

    print("Thanks for playing QuizCraft. Goodbye!")


if __name__ == "__main__":
    main()
