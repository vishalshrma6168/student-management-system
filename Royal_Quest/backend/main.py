from pathlib import Path
import json
import secrets
import string

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.game_logic import create_round, check_wazir_guess

app = FastAPI(title="Royal Quest", description="Raja Wazir Sipahi Chor Game", version="1.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SCORES_FILE = Path(__file__).parent / "scores.json"
current_game: dict = {}
guess_submitted = False
rooms: dict[str, dict] = {}


def load_scores() -> dict[str, int]:
    if not SCORES_FILE.exists():
        return {}
    try:
        content = json.loads(SCORES_FILE.read_text(encoding="utf-8"))
        if not isinstance(content, dict):
            return {}
        return {
            str(player): int(score)
            for player, score in content.items()
            if isinstance(player, str) and isinstance(score, int)
        }
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return {}


total_scores: dict[str, int] = load_scores()


def save_scores() -> None:
    SCORES_FILE.write_text(json.dumps(total_scores, ensure_ascii=False, indent=2), encoding="utf-8")


class RoundRequest(BaseModel):
    players: list[str] = Field(min_length=4, max_length=4)


class GuessRequest(BaseModel):
    wazir_guess: str = Field(min_length=1, max_length=80)


class RoomCreateRequest(BaseModel):
    player_name: str = Field(min_length=1, max_length=40)


class RoomJoinRequest(BaseModel):
    player_name: str = Field(min_length=1, max_length=40)


class RoomPlayerRequest(BaseModel):
    player_id: str = Field(min_length=1, max_length=80)


class RoomGuessRequest(RoomPlayerRequest):
    guess: str = Field(min_length=1, max_length=40)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "frontend" / "index.html")


@app.get("/health")
def health():
    return {"status": "Online", "server": "Royal Quest"}


@app.get("/game/scores")
def get_scores():
    return {"total_scores": total_scores}


@app.post("/game/new-round")
def new_round(request: RoundRequest):
    global current_game, guess_submitted
    try:
        current_game = create_round(request.players)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    guess_submitted = False
    for player in current_game:
        total_scores.setdefault(player, 0)
    save_scores()
    return {"message": "Naya round shuru!", "players": current_game, "total_scores": total_scores}


@app.post("/game/guess")
def guess_chor(request: GuessRequest):
    global guess_submitted
    if not current_game:
        raise HTTPException(status_code=400, detail="Pehle game start karo!")
    if guess_submitted:
        raise HTTPException(status_code=400, detail="Is round ka guess pehle hi submit ho chuka hai!")
    guess = request.wazir_guess.strip()
    if not any(player.casefold() == guess.casefold() for player in current_game):
        raise HTTPException(status_code=422, detail="Guess mein kisi ek player ka naam likho.")
    result = check_wazir_guess(current_game, guess)
    guess_submitted = True
    for player, details in result["players"].items():
        total_scores[player] = total_scores.get(player, 0) + details["points"]
    save_scores()
    result["total_scores"] = total_scores
    return result


def room_for(code: str) -> dict:
    room = rooms.get(code.upper())
    if room is None:
        raise HTTPException(status_code=404, detail="Room nahi mila. Code check karke dobara try karo.")
    return room


def room_player(room: dict, player_id: str) -> dict:
    player = next((item for item in room["players"] if item["id"] == player_id), None)
    if player is None:
        raise HTTPException(status_code=403, detail="Player session nahi mila. Room dobara join karo.")
    return player


def room_view(room: dict, player_id: str) -> dict:
    me = room_player(room, player_id)
    game = room["game"]
    return {
        "code": room["code"],
        "players": [
            {"name": p["name"], "score": p["score"], "is_host": p["id"] == room["host_id"]}
            for p in room["players"]
        ],
        "phase": room["phase"],
        "my_name": me["name"],
        "my_role": game.get(me["name"], {}).get("role") if game else None,
        "is_host": me["id"] == room["host_id"],
        "result": room.get("result"),
    }


@app.post("/game/rooms")
def create_room(request: RoomCreateRequest):
    name = request.player_name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Player name khaali nahi ho sakta.")
    code = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))
    player_id = secrets.token_urlsafe(24)
    room = {
        "code": code,
        "host_id": player_id,
        "players": [{"id": player_id, "name": name, "score": 0}],
        "phase": "lobby",
        "game": {},
        "result": None,
    }
    rooms[code] = room
    return {"player_id": player_id, "room": room_view(room, player_id)}


@app.post("/game/rooms/{code}/join")
def join_room(code: str, request: RoomJoinRequest):
    room = room_for(code)
    if room["phase"] != "lobby":
        raise HTTPException(status_code=400, detail="Round shuru ho chuka hai; agle round ke liye wait karo.")
    if len(room["players"]) >= 4:
        raise HTTPException(status_code=400, detail="Room mein chaar players pehle se hain.")
    name = request.player_name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Player name khaali nahi ho sakta.")
    if any(p["name"].casefold() == name.casefold() for p in room["players"]):
        raise HTTPException(status_code=409, detail="Is naam ka player pehle se room mein hai.")
    player_id = secrets.token_urlsafe(24)
    room["players"].append({"id": player_id, "name": name, "score": 0})
    return {"player_id": player_id, "room": room_view(room, player_id)}


@app.get("/game/rooms/{code}")
def get_room(code: str, player_id: str):
    return room_view(room_for(code), player_id)


@app.post("/game/rooms/{code}/start")
def start_room_round(code: str, request: RoomPlayerRequest):
    room = room_for(code)
    player = room_player(room, request.player_id)
    if player["id"] != room["host_id"]:
        raise HTTPException(status_code=403, detail="Sirf room host round shuru kar sakta hai.")
    if len(room["players"]) != 4:
        raise HTTPException(status_code=400, detail="Round ke liye chaar players ka join hona zaroori hai.")
    room["game"] = create_round([p["name"] for p in room["players"]])
    room["phase"] = "playing"
    room["result"] = None
    return room_view(room, request.player_id)


@app.post("/game/rooms/{code}/guess")
def room_guess(code: str, request: RoomGuessRequest):
    room = room_for(code)
    player = room_player(room, request.player_id)
    if room["phase"] != "playing":
        raise HTTPException(status_code=400, detail="Abhi guess submit nahi ho sakta.")
    if room["game"].get(player["name"], {}).get("role") != "Wazir":
        raise HTTPException(status_code=403, detail="Sirf Wazir guess submit kar sakta hai.")
    result = check_wazir_guess(room["game"], request.guess)
    room["phase"] = "finished"
    room["result"] = result["message"]
    for member in room["players"]:
        member["score"] += room["game"][member["name"]]["points"]
    return room_view(room, request.player_id)


@app.post("/game/rooms/{code}/next")
def next_room_round(code: str, request: RoomPlayerRequest):
    room = room_for(code)
    player = room_player(room, request.player_id)
    if player["id"] != room["host_id"]:
        raise HTTPException(status_code=403, detail="Sirf room host agla round shuru kar sakta hai.")
    if room["phase"] != "finished":
        raise HTTPException(status_code=400, detail="Pehle current round complete karo.")
    room["game"] = create_round([p["name"] for p in room["players"]])
    room["phase"] = "playing"
    room["result"] = None
    return room_view(room, request.player_id)
