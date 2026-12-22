import random

from .tarot_cards import tarot_cards


def draw_tarot_cards(number):

    if not 1 <= number <= 10:
        raise ValueError("Card number must be between 1 and 10.")

    selected_cards = random.sample(tarot_cards, number)

    results = []

    for card in selected_cards:

        is_upright = random.choice([True, False])

        if is_upright:
            position = "正位"
            meaning = card["upright"]
        else:
            position = "逆位"
            meaning = card["reversed"]

        results.append({
            "id": card["id"],
            "name": card["name"],
            "english": card["english"],
            "arcana": card["arcana"],
            "suit": card["suit"],
            "position": position,
            "meaning": meaning
        })

    return results