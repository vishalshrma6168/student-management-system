import random

ROLES = {
    "Raja": 1000,
    "Wazir": 800,
    "Sipahi": 500,
    "Chor": 0,
}


def create_round(players: list[str]) -> dict:
    """Assign one unique role to each of four non-empty player names."""
    if len(players) != 4:
        raise ValueError("Exactly 4 players are required!")

    cleaned_players = [player.strip() for player in players]
    if any(not player for player in cleaned_players):
        raise ValueError("Player names cannot be empty!")
    if len({player.casefold() for player in cleaned_players}) != 4:
        raise ValueError("Player names must be unique!")

    roles = list(ROLES)
    random.shuffle(roles)
    return {
        player: {"role": role, "points": ROLES[role]}
        for player, role in zip(cleaned_players, roles)
    }


def check_wazir_guess(game_result: dict, wazir_guess: str) -> dict:
    chor = next(player for player, details in game_result.items() if details["role"] == "Chor")
    wazir = next(player for player, details in game_result.items() if details["role"] == "Wazir")

    correct = wazir_guess.strip().casefold() == chor.casefold()
    game_result[wazir]["points"] = 800 if correct else 0
    game_result[chor]["points"] = 0 if correct else 800

    return {
        "message": (
            "Sahi jawab! Wazir ne Chor ko pakad liya!"
            if correct
            else "Galat jawab! Chor bach gaya!"
        ),
        "result": "Correct" if correct else "Wrong",
        "players": game_result,
    }
