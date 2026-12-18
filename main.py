from api import fetch_questions
from models import Deck, QuizSession
from storage import get_player_progress, load_decks, save_decks, save_result


def get_player_name():
    while True:
        name = input("Enter your name: ").strip()

        if name:
            return " ".join(name.split())

        print("Player name cannot be empty. Please try again.")


def build_decks(deck_data):
    decks = []

    for data in deck_data:
        if not isinstance(data, dict):
            print("Skipping invalid deck data.")
            continue

        name = str(data.get("name", "")).strip()
        questions = data.get("questions")

        if not name or not isinstance(questions, list):
            print("Skipping deck with an invalid name or question list.")
            continue

        deck = Deck(name, questions)
        if not deck.questions:
            print("Skipping deck with no valid questions: " + name)
            continue

        decks.append(deck)

    return decks


def choose_deck(decks):
    print("\nAvailable decks:")
    for number, deck in enumerate(decks, start=1):
        print(str(number) + ". " + deck.name + " (" + str(len(deck.questions)) + " questions)")

    while True:
        choice = input("Choose a deck number: ").strip()

        if choice.isdigit():
            deck_number = int(choice)
            if 1 <= deck_number <= len(decks):
                return decks[deck_number - 1]

        print("Invalid deck selection. Please enter a number from 1 to " + str(len(decks)) + ".")


def to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def view_stats(player_name, decks):
    player_progress = get_player_progress(player_name)

    print("\n--- My Statistics ---")
    print("Player: " + player_name)

    if not decks:
        print("No decks are available.")
        return

    for deck in decks:
        stats = player_progress.get(deck.name, {})
        if not isinstance(stats, dict):
            stats = {}

        attempts = to_int(stats.get("attempts", 0))
        best_score = to_int(stats.get("best_score", 0))
        best_total = to_int(stats.get("best_total", 0))
        best_percentage = to_float(stats.get("best_percentage", 0.0))

        score_text = str(best_score)
        if best_total > 0:
            score_text = score_text + "/" + str(best_total)

        print("\nDeck: " + deck.name)
        print("Number of attempts: " + str(attempts))
        print("Best score: " + score_text)
        print("Best score percentage: " + str(round(best_percentage, 2)) + "%")


def play_one_quiz(decks, player_name):
    deck = choose_deck(decks)
    session = QuizSession(deck)
    result = session.run()

    if result["total"] > 0:
        if save_result(player_name, result):
            print("Progress saved.")
        else:
            print("Quiz finished, but progress could not be saved.")

def ask_question_count():
    while True:
        value = input("How many questions? (5-10): ").strip()
        if value.isdigit():
            amount = int(value)
            if 5 <= amount <= 10:
                return amount
        print("Please enter a number from 5 to 10.")


def ask_difficulty():
    options = {
        "1": "easy",
        "2": "medium",
        "3": "hard",
    }

    print("\nChoose difficulty:")
    print("1. Easy")
    print("2. Medium")
    print("3. Hard")

    while True:
        choice = input("Choose an option (1-3): ").strip()
        if choice in options:
            return options[choice]
        print("Invalid choice. Please enter 1, 2, or 3.")


def deck_name_exists(name, decks):
    cleaned_name = " ".join(name.split()).lower()
    for deck in decks:
        if deck.name.lower() == cleaned_name:
            return True
    return False


def question_to_dict(question):
    return {
        "text": question.text,
        "answer": question.answer,
        "choices": list(question.choices),
    }


def save_online_deck(questions, decks):
    while True:
        choice = input("\nWould you like to save these questions as a new deck? (y/n): ").strip().lower()
        if choice in ("y", "yes"):
            break
        if choice in ("n", "no"):
            print("Online deck was not saved.")
            return
        print("Please enter y or n.")

    while True:
        name = input("Enter a name for the new deck: ").strip()
        name = " ".join(name.split())

        if not name:
            print("Deck name cannot be empty.")
            continue

        if deck_name_exists(name, decks):
            print("A deck with that name already exists. Please choose a different name.")
            continue

        deck_data = load_decks()
        deck_data.append({
            "name": name,
            "questions": [question_to_dict(question) for question in questions],
        })

        if save_decks(deck_data):
            decks.append(Deck(name, [question_to_dict(question) for question in questions]))
            print("Saved new deck: " + name)
        else:
            print("Could not save the online deck.")
        return


def play_online_quiz(decks, player_name):
    amount = ask_question_count()
    difficulty = ask_difficulty()

    print("\nFetching questions from Open Trivia Database...")
    questions, error_message = fetch_questions(amount, difficulty)

    if error_message:
        print("Online quiz is not available right now.")
        print(error_message)
        print("You can still play a local deck from the main menu.")
        return

    deck_name = "Online Quiz (" + difficulty.capitalize() + ")"
    deck = Deck(deck_name, questions)

    if not deck.questions:
        print("No valid online questions were available. Please try again later.")
        return

    session = QuizSession(deck)
    result = session.run()

    if result["total"] > 0:
        if save_result(player_name, result):
            print("Progress saved.")
        else:
            print("Quiz finished, but progress could not be saved.")

    save_online_deck(questions, decks)


def show_menu():
    print("\n--- Main Menu ---")
    print("1. Choose deck and play quiz")
    print("2. Play online quiz")
    print("3. View my stats")
    print("4. Quit")


def main():
    print("Welcome to QuizCraft!")
    player_name = get_player_name()
    decks = build_decks(load_decks())

    while True:
        show_menu()
        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            if decks:
                play_one_quiz(decks, player_name)
            else:
                print("No decks are available. Check decks.json.")
        elif choice == "2":
            play_online_quiz(decks, player_name)
        elif choice == "3":
            view_stats(player_name, decks)
        elif choice == "4":
            print("Thanks for playing QuizCraft. Goodbye!")
            break
        else:
            print("Invalid menu choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
