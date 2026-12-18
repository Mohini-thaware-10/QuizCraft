from models import Deck, QuizSession
from storage import get_player_progress, load_decks, save_result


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
        save_result(player_name, result)
        print("Progress saved.")


def show_menu():
    print("\n--- Main Menu ---")
    print("1. Choose deck and play quiz")
    print("2. View my stats")
    print("3. Quit")


def main():
    print("Welcome to QuizCraft!")
    player_name = get_player_name()
    decks = build_decks(load_decks())

    while True:
        show_menu()
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            if decks:
                play_one_quiz(decks, player_name)
            else:
                print("No decks are available. Check decks.json.")
        elif choice == "2":
            view_stats(player_name, decks)
        elif choice == "3":
            print("Thanks for playing QuizCraft. Goodbye!")
            break
        else:
            print("Invalid menu choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
