from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid

app = FastAPI(title="Mystery Detective API", description="A text-based detective game played over API calls.")

# data

ROOMS = {
    "entrance": {
        "name": "Mansion Entrance",
        "description": "A grand entrance hall. A chandelier flickers overhead. There's a faint smell of gunpowder.",
        "clue": "A muddy boot print near the door. Size 11.",
        "exits": ["library", "dining_room"]
    },
    "library": {
        "name": "Library",
        "description": "Walls lined with dusty books. One shelf looks recently disturbed.",
        "clue": "A torn page on the floor. It reads: 'meet me at midnight'.",
        "exits": ["entrance", "study"]
    },
    "dining_room": {
        "name": "Dining Room",
        "description": "A long table set for dinner, but one chair is knocked over.",
        "clue": "A half-empty glass of wine with a strange residue at the bottom.",
        "exits": ["entrance", "kitchen"]
    },
    "study": {
        "name": "Study",
        "description": "A locked desk dominates the room. A portrait on the wall has been moved recently.",
        "clue": "Behind the portrait: a hidden safe, left open and empty.",
        "exits": ["library"]
    },
    "kitchen": {
        "name": "Kitchen",
        "description": "Pots and pans everywhere. A back door is slightly ajar.",
        "clue": "A knife missing from the knife block. One slot is empty.",
        "exits": ["dining_room"]
    }
}

# in memory game sessions
sessions = {}


class Action(BaseModel):
    action: str  # "go <room>" or "examine"


@app.get("/")
def root():
    return {
        "message": "Welcome to the Mystery Detective API.",
        "hint": "Start a new game at /game/new"
    }

@app.get("/game/new")
def new_game():
    player_id = str(uuid.uuid4())[:8]
    sessions[player_id] = {
        "current_room": "entrance",
        "visited": ["entrance"],
        "clues_found": []
    }
    room = ROOMS["entrance"]
    return {
        "player_id": player_id,
        "message": "A body has been found at Blackwood Mansion. You are the detective on the case.",
        "location": room["name"],
        "description": room["description"],
        "exits": room["exits"]
    }

@app.get("/game/rooms/all")
def list_rooms():
    return {
        "rooms": [
            {"id": rid, "name": r["name"], "exits": r["exits"]}
            for rid, r in ROOMS.items()
        ]
    }

@app.get("/game/{player_id}")
def get_state(player_id: str):
    if player_id not in sessions:
        raise HTTPException(status_code=404, detail="Game session not found.")
    session = sessions[player_id]
    room = ROOMS[session["current_room"]]
    return {
        "player_id": player_id,
        "location": room["name"],
        "description": room["description"],
        "exits": room["exits"],
        "visited_rooms": session["visited"],
        "clues_found": session["clues_found"]
    }

@app.post("/game/{player_id}/action")
def take_action(player_id: str, body: Action):
    if player_id not in sessions:
        raise HTTPException(status_code=404, detail="Game session not found.")

    session = sessions[player_id]
    action = body.action.lower().strip()
    room = ROOMS[session["current_room"]]

    if action.startswith("go "):
        destination = action[3:].strip()
        if destination not in room["exits"]:
            return {"message": f"You can't go to '{destination}' from here.", "exits": room["exits"]}
        session["current_room"] = destination
        if destination not in session["visited"]:
            session["visited"].append(destination)
        new_room = ROOMS[destination]
        return {
            "message": f"You move to the {new_room['name']}.",
            "location": new_room["name"],
            "description": new_room["description"],
            "exits": new_room["exits"]
        }

    elif action == "examine":
        clue = room["clue"]
        if clue not in session["clues_found"]:
            session["clues_found"].append(clue)
        return {
            "message": "You examine the room carefully.",
            "clue_found": clue,
            "total_clues": len(session["clues_found"])
        }

    else:
        return {"message": f"Unknown action: '{action}'. Try 'go <room>' or 'examine'."}