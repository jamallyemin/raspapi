import os
import json
import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="detective api")
DB = "data.json"

def get_db():
    if not os.path.exists(DB):
        return {}
    with open(DB, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB, "w") as f:
        json.dump(data, f, indent=2)

MAP = {
    "entrance": {
        "name": "mansion entrance",
        "text": "a grand entrance hall. a chandelier flickers overhead. there's a faint smell of gunpowder.",
        "clue": "a muddy size 11 boot print near the door.",
        "exits": ["library", "dining_room"]
    },
    "library": {
        "name": "library",
        "text": "walls lined with dusty books. one shelf looks recently disturbed.",
        "clue": "a torn page on the floor that reads: 'meet me at midnight'.",
        "exits": ["entrance", "study"]
    },
    "dining_room": {
        "name": "dining room",
        "text": "a long table set for dinner, but one chair is knocked over.",
        "clue": "a half-empty glass of wine with a strange residue at the bottom.",
        "exits": ["entrance", "kitchen"]
    },
    "study": {
        "name": "study",
        "text": "a locked desk dominates the room. a portrait on the wall has been moved recently.",
        "clue": "behind the portrait: a hidden safe, left open and empty.",
        "exits": ["library"]
    },
    "kitchen": {
        "name": "kitchen",
        "text": "pots and pans everywhere. a back door is slightly ajar.",
        "clue": "a knife missing from the block. one slot is completely empty.",
        "exits": ["dining_room"]
    }
}

class UserInput(BaseModel):
    action: str

@app.get("/")
def index():
    return {
        "status": "online",
        "msg": "welcome to the mystery detective api.",
        "start": "/game/new"
    }

@app.get("/game/new")
def start_game():
    token = str(uuid.uuid4())[:8]
    db = get_db()
    
    db[token] = {
        "room": "entrance",
        "history": ["entrance"],
        "clues": []
    }
    save_db(db)
    
    start_room = MAP["entrance"]
    return {
        "id": token,
        "msg": "a body was found at blackwood mansion. find out what happened.",
        "room": start_room["name"],
        "desc": start_room["text"],
        "exits": start_room["exits"]
    }

@app.get("/game/rooms")
def get_map():
    return {"total": len(MAP), "rooms": list(MAP.keys())}

@app.get("/game/{token}")
def check_status(token: str):
    db = get_db()
    if token not in db:
        raise HTTPException(status_code=404, detail="session not found.")
        
    player = db[token]
    current = MAP[player["room"]]
    return {
        "id": token,
        "room": current["name"],
        "desc": current["text"],
        "exits": current["exits"],
        "clues": player["clues"],
        "visited": player["history"]
    }

@app.post("/game/{token}/action")
def handle_action(token: str, input: UserInput):
    db = get_db()
    if token not in db:
        raise HTTPException(status_code=404, detail="session not found.")

    player = db[token]
    cmd = input.action.lower().strip()
    current = MAP[player["room"]]

    if cmd.startswith("go "):
        target = cmd[3:].strip()
        if target not in current["exits"]:
            return {"err": "invalid move.", "exits": current["exits"]}
            
        player["room"] = target
        if target not in player["history"]:
            player["history"].append(target)
            
        save_db(db)
        next_room = MAP[target]
        return {
            "msg": f"moved to {next_room['name']}.",
            "room": next_room["name"],
            "desc": next_room["text"],
            "exits": next_room["exits"]
        }

    elif cmd == "examine":
        found_clue = current["clue"]
        if found_clue not in player["clues"]:
            player["clues"].append(found_clue)
            save_db(db)
            
        return {
            "msg": "you searched the room.",
            "clue": found_clue,
            "all_clues": player["clues"]
        }

    return {"err": "unknown command. use 'go <room>' or 'examine'."}
