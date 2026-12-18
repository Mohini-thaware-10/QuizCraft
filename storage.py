import json
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DECKS_FILE = os.path.join(BASE_DIR, "decks.json")
PROGRESS_FILE = os.path.join(BASE_DIR, "progress.json")


def save_progress(progress, filename=PROGRESS_FILE):
    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(progress, file, indent=4)
        return True
    except OSError as error:
        print("Error: Could not save " + filename + ". " + str(error))
        return False


def load_decks(filename=DECKS_FILE):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            decks = json.load(file)
    except FileNotFoundError:
        print("Error: Could not find " + filename + ".")
        return []
    except json.JSONDecodeError:
        print("Error: " + filename + " does not contain valid JSON.")
        return []
    except OSError as error:
        print("Error: Could not read " + filename + ". " + str(error))
        return []

    if not isinstance(decks, list):
        print("Error: " + filename + " must contain a list of decks.")
        return []

    return decks


def load_progress(filename=PROGRESS_FILE):
    if not os.path.exists(filename):
        try:
            save_progress({}, filename)
        except OSError as error:
            print("Error: Could not create " + filename + ". " + str(error))
        return {}

    try:
        with open(filename, "r", encoding="utf-8") as file:
            progress = json.load(file)
    except json.JSONDecodeError:
        print("Error: " + filename + " does not contain valid JSON.")
        return {}
    except OSError as error:
        print("Error: Could not read " + filename + ". " + str(error))
        return {}

    if not isinstance(progress, dict):
        print("Error: " + filename + " has an invalid format.")
        return {}

    return progress


def get_player_progress(player_name, filename=PROGRESS_FILE):
    progress = load_progress(filename)
    players = progress.get("players", {})

    if not isinstance(players, dict):
        return {}

    player_progress = players.get(player_name, {})
    if not isinstance(player_progress, dict):
        return {}

    return player_progress


def save_result(player_name, result, filename=PROGRESS_FILE):
    progress = load_progress(filename)

    players = progress.get("players", {})
    if not isinstance(players, dict):
        players = {}
    progress["players"] = players

    player_progress = players.get(player_name, {})
    if not isinstance(player_progress, dict):
        player_progress = {}
    players[player_name] = player_progress

    deck_name = clean_name(result.get("deck"))
    if not clean_name(player_name) or not deck_name:
        return False

    try:
        score = int(result.get("score", 0))
        total = int(result.get("total", 0))
    except (TypeError, ValueError):
        return False

    deck_stats = player_progress.get(deck_name, {})
    if not isinstance(deck_stats, dict):
        deck_stats = {}
    player_progress[deck_name] = deck_stats

    percentage = 0.0
    if total > 0:
        percentage = (score / total) * 100

    attempts = int(deck_stats.get("attempts", 0)) + 1
    best_score = int(deck_stats.get("best_score", 0))
    best_total = int(deck_stats.get("best_total", 0))
    best_percentage = float(deck_stats.get("best_percentage", 0.0))

    if score > best_score or (
        score == best_score and percentage > best_percentage
    ):
        best_score = score
        best_total = total
        best_percentage = percentage

    deck_stats["attempts"] = attempts
    deck_stats["best_score"] = best_score
    deck_stats["best_total"] = best_total
    deck_stats["best_percentage"] = round(best_percentage, 2)
    deck_stats["last_played"] = result.get("date", "")

    return save_progress(progress, filename)


def clean_name(value):
    if value is None:
        return ""
    return " ".join(str(value).split())

def save_decks(decks, filename=DECKS_FILE):
    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(decks, file, indent=4)
        return True
    except OSError as error:
        print("Error: Could not save " + filename + ". " + str(error))
        return False
