from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal
from playlistSorter import PlaylistSorter
from google import genai
from google.genai import types
import os

class ChatSong(BaseModel):
    id: str | None = None
    uri: str
    name: str
    artists: list[str]
    album: str
    release_date: str
    duration_ms: int
    explicit: bool


class PlaylistContext(BaseModel):
    id: str
    name: str
    songs: list[ChatSong]


class ChatRequest(BaseModel):
    message: str
    playlist: PlaylistContext | None = None


# Add it here
class AIChatResponse(BaseModel):
    reply: str
    offer_create: bool = False
    playlist_name: str | None = None
    track_uris: list[str] = Field(default_factory=list)


class Song(BaseModel):
    name: str
    artist: str
    duration: int
    release_date: str

app = FastAPI()

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


# Models must be defined before endpoints use them.
class ChatSong(BaseModel):
    id: str | None = None
    uri: str
    name: str
    artists: list[str]
    album: str
    release_date: str
    duration_ms: int
    explicit: bool


class PlaylistContext(BaseModel):
    id: str
    name: str
    songs: list[ChatSong]


class ChatRequest(BaseModel):
    message: str
    playlist: PlaylistContext | None = None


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


@app.get("/api/health")
def health():
    return {
        "status": "online",
        "message": "Spotify AI backend is running!"
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    prompt = request.message

    if request.playlist:
        song_lines = []

        for index, song in enumerate(
            request.playlist.songs,
            start=1
        ):
            artists = ", ".join(song.artists)

            song_lines.append(
                f"{index}. {song.name} by {artists} "
                f"| Album: {song.album} "
                f"| Released: {song.release_date} "
                f"| Duration: {song.duration_ms} ms "
                f"| Spotify URI: {song.uri}"
            )

        songs_text = "\n".join(song_lines)

        prompt = (
            f"User message:\n{request.message}\n\n"
            f"Selected playlist: {request.playlist.name}\n"
            f"Playlist ID: {request.playlist.id}\n"
            f"Number of songs: {len(request.playlist.songs)}\n\n"
            f"Songs:\n{songs_text}"
        )

        print(
            f"Received playlist '{request.playlist.name}' "
            f"with {len(request.playlist.songs)} songs"
        )
    else:
        print("No playlist was received")

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are a music playlist assistant. "
                "Use only songs from the supplied playlist. "
                "When you have prepared a playlist that the user can create, "
                "set offer_create to true, provide a playlist_name, and return "
                "the selected Spotify track URIs in the desired order. "
                "Never invent Spotify URIs."
            ),
            response_mime_type="application/json",
            response_schema=AIChatResponse
        )
    )

    result = AIChatResponse.model_validate_json(response.text)

    playlist_proposal = None

    if (result.offer_create and result.playlist_name and result.track_uris):
        playlist_proposal = {
            "name": result.playlist_name,
            "track_uris": result.track_uris
        }
    return {
        "reply": result.reply,
        "playlist_proposal": playlist_proposal
    }

@app.post("/api/sort")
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