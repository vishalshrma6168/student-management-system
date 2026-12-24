# Royal Quest

Royal Quest is a four-player Raja, Wazir, Sipahi, Chor party game. A host creates a room, three other players join with the room code, and the host starts the round. Each player can reveal only their own role. The Wazir chooses who they think is the Chor.

## Game rules

| Role | Points |
| --- | ---: |
| Raja | 1000 |
| Wazir | 800 for a correct guess, 0 for a wrong guess |
| Sipahi | 500 |
| Chor | 0 when caught, 800 when the Wazir guesses wrong |

## Run on Windows

Open PowerShell in the project folder and run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open <http://127.0.0.1:8000/> in a browser. Keep the PowerShell window open while playing. Press `Ctrl+C` to stop the server.

## Run on macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Then open <http://127.0.0.1:8000/>.

## Project structure

```text
backend/
  frontend/index.html   Browser game interface
  game_logic.py         Role assignment and scoring rules
  main.py               FastAPI routes and room management
requirements.txt        Python dependencies
render.yaml             Render web-service configuration
```

## API routes

- `GET /health` — check whether the server is running.
- `POST /game/rooms` — create a room with a player's name.
- `POST /game/rooms/{code}/join` — join a room with its six-character code.
- `GET /game/rooms/{code}?player_id=...` — refresh the player's room view.
- `POST /game/rooms/{code}/start` — host starts a round when four players have joined.
- `POST /game/rooms/{code}/guess` — the Wazir submits a guess.
- `POST /game/rooms/{code}/next` — host starts the next round.

## Notes

Room state is kept in the running server's memory. Restarting the server ends active rooms. The room-code multiplayer flow works when all players can reach the same server; playing from different networks requires deploying the app to a public web host.
