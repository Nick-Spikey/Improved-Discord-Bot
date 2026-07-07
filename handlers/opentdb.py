import requests
import html
from utils.categories_ids import TRIVIA_CATEGORIES


def get_category_id(category_name: str):
    if category_name.lower() == "any":
        return None

    for category_id, name in TRIVIA_CATEGORIES.items():
        if name.lower() == category_name.lower():
            return category_id

    return None

def fetch_questions(amount: int, category: str, difficulty: str):

    base_url = "https://opentdb.com/api.php"
    params = [f"amount={amount}"]

    cat_id = get_category_id(category)
    if cat_id is not None:
        params.append(f"category={cat_id}")

    if difficulty.lower() != "any":
        params.append(f"difficulty={difficulty.lower()}")

    url = base_url + "?" + "&".join(params)

    res = requests.get(url)
    data = res.json()

    questions = []

    for item in data["results"]:
        questions.append({
            "question": html.unescape(item["question"]),
            "correct": html.unescape(item["correct_answer"]),
            "wrong": [html.unescape(x) for x in item["incorrect_answers"]]
        })

    return questions