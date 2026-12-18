import html
import random

import requests

from models import CHOICE_LETTERS, Question


API_URL = "https://opentdb.com/api.php"

RESPONSE_CODES = {
    0: "Success",
    1: "No results. The API does not have enough questions for your request.",
    2: "Invalid parameter sent to the API.",
    3: "Token not found.",
    4: "Token is empty.",
    5: "Rate limit reached. Please wait a moment and try again.",
}


def fetch_questions(amount, difficulty=None):
    """Fetch questions from Open Trivia Database and return Question objects."""
    params = {
        "amount": amount,
        "type": "multiple",
    }

    if difficulty:
        params["difficulty"] = str(difficulty).lower()

    try:
        response = requests.get(API_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as error:
        return None, "Could not reach the trivia service. " + str(error)

    try:
        data = response.json()
    except ValueError:
        return None, "The trivia service returned invalid data."

    if not isinstance(data, dict):
        return None, "The trivia service returned an unexpected response."

    response_code = data.get("response_code")
    if response_code != 0:
        message = RESPONSE_CODES.get(
            response_code,
            "The trivia service returned an unknown error (code " + str(response_code) + ").",
        )
        return None, message

    results = data.get("results")
    if not isinstance(results, list) or not results:
        return None, "No questions were returned by the trivia service."

    questions = []
    for item in results:
        question = convert_api_question(item)
        if question is not None:
            questions.append(question)

    if not questions:
        return None, "The trivia service returned questions in an unexpected format."

    return questions, ""

def convert_api_question(item):
    """Convert one OpenTDB result into a Question object for our app."""
    if not isinstance(item, dict):
        return None

    question_text = html.unescape(str(item.get("question", ""))).strip()
    correct_answer = html.unescape(str(item.get("correct_answer", ""))).strip()
    incorrect_answers = item.get("incorrect_answers", [])

    if not question_text or not correct_answer or not isinstance(incorrect_answers, list):
        return None

    choices = [correct_answer]
    for answer in incorrect_answers:
        cleaned = html.unescape(str(answer)).strip()
        if cleaned:
            choices.append(cleaned)

    # OpenTDB multiple-choice questions should have 4 choices.
    if len(choices) < 2:
        return None

    random.shuffle(choices)

    try:
        correct_index = choices.index(correct_answer)
    except ValueError:
        return None

    if correct_index >= len(CHOICE_LETTERS):
        return None

    correct_letter = CHOICE_LETTERS[correct_index]
    return Question(question_text, correct_letter, choices)
