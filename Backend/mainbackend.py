from fastapi import FastAPI;
from fastapi.middleware.cors import CORSMiddleware;
from pydantic import BaseModel;
from typing import Literal;
from playlistSorter import PlaylistSorter;
from pydantic import BaseModel;
import os;
from google import genai;
#COMMAND AND HAS TO BE IN THE BACKEND: python -m uvicorn mainbackend:app --reload --host 127.0.0.1 --port 8000
# Create the FastAPI application

client = genai.Client(api_key=os.environ["PUT API KEY HERE"])

# Allow JavaScript to communicate with Python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# Test endpoint
@app.get("/api/health")
def health():
    return {
        "status": "online",
        "message": "Spotify AI backend is running!"
    }
# =====================================
# SONG DATA MODEL
# =====================================

class Song(BaseModel):
    name: str
    artist: str
    duration: int
    release_date: str


class SortRequest(BaseModel):
    songs: list[Song]
    method: Literal[
        "name",
        "artist",
        "duration",
        "release_date"
    ]


# =====================================
# SORT PLAYLIST
# =====================================

@app.post("/api/chat")
def chat(request: ChatRequest):

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=request.message,
        config={
            "system_instruction": (
                "You are a friendly music planning assistant. "
                "Help users describe their desired playlist moods "
                "and organization preferences. "
                "Do not claim to have analyzed their Spotify songs."
            )
        }
    )

    return {
        "reply": response.text or "I couldn't generate a response."
    }
def sort_playlist(request: SortRequest):

    songs = [
        song.model_dump()
        for song in request.songs
    ]

    sorter = PlaylistSorter(songs)

    sorted_songs = sorter.sort(request.method)

    return {
        "status": "success",
        "method": request.method,
        "songs": sorted_songs
    }
# =====================================
# CHAT REQUEST MODEL
# =====================================

class ChatRequest(BaseModel):
    message: str


# =====================================
# CHAT ENDPOINT
# =====================================

@app.post("/api/chat")
def chat(request: ChatRequest):

    message = request.message.lower()

    if "workout" in message or "gym" in message:
        reply = "You want an energetic workout playlist!"
    elif "chill" in message or "relax" in message:
        reply = "You want a relaxing playlist!"
    elif "study" in message:
        reply = "You want music suitable for studying!"
    else:
        reply = "Tell me what kind of playlist you want!"
    return {
        "reply": reply
    }