import os
from datetime import datetime, timezone
from urllib import parse, request
from urllib.error import HTTPError, URLError
import json

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from utils.predictor import predict_sentiment


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Movie review text to analyze")


app = FastAPI(
    title="AI Movie Sentiment API",
    description="RoBERTa powered sentiment classifier"
)

TMDB_API_BASE = "https://api.themoviedb.org/3/discover/movie"
GENRE_ID_MAP = {
    "Action": 28,
    "Drama": 18,
    "Sci-Fi": 878,
    "Thriller": 53,
}
FALLBACK_MOVIES = {
    "Action": [
        {"title": "Furiosa: A Mad Max Saga", "rating": 7.6, "votes": 160000, "popularity": 81.2},
        {"title": "Mission: Impossible – Dead Reckoning", "rating": 7.7, "votes": 420000, "popularity": 73.5},
        {"title": "John Wick: Chapter 4", "rating": 7.7, "votes": 390000, "popularity": 71.1},
        {"title": "The Fall Guy", "rating": 7.0, "votes": 110000, "popularity": 66.8},
    ],
    "Drama": [
        {"title": "Oppenheimer", "rating": 8.3, "votes": 1100000, "popularity": 88.4},
        {"title": "Poor Things", "rating": 7.8, "votes": 410000, "popularity": 69.7},
        {"title": "The Holdovers", "rating": 7.9, "votes": 210000, "popularity": 64.4},
        {"title": "Past Lives", "rating": 7.8, "votes": 185000, "popularity": 63.1},
    ],
    "Sci-Fi": [
        {"title": "Dune: Part Two", "rating": 8.5, "votes": 780000, "popularity": 92.0},
        {"title": "The Creator", "rating": 6.8, "votes": 180000, "popularity": 62.9},
        {"title": "Godzilla Minus One", "rating": 7.9, "votes": 240000, "popularity": 67.0},
        {"title": "Kingdom of the Planet of the Apes", "rating": 6.9, "votes": 150000, "popularity": 65.3},
    ],
    "Thriller": [
        {"title": "The Batman", "rating": 7.8, "votes": 820000, "popularity": 74.6},
        {"title": "Saltburn", "rating": 7.0, "votes": 260000, "popularity": 61.5},
        {"title": "The Killer", "rating": 6.7, "votes": 190000, "popularity": 59.8},
        {"title": "Civil War", "rating": 7.1, "votes": 140000, "popularity": 64.2},
    ],
}


def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _tmdb_key() -> str | None:
    key = os.getenv("TMDB_API_KEY", "").strip()
    return key if key else None


def _fetch_tmdb_movies(genre: str, limit: int) -> list[dict]:
    genre_id = GENRE_ID_MAP[genre]
    key = _tmdb_key()
    if not key:
        raise RuntimeError("TMDB_API_KEY not configured")

    query_params = parse.urlencode(
        {
            "api_key": key,
            "with_genres": genre_id,
            "sort_by": "popularity.desc",
            "vote_count.gte": 300,
            "include_adult": "false",
            "language": "en-US",
            "page": 1,
        }
    )
    url = f"{TMDB_API_BASE}?{query_params}"

    with request.urlopen(url, timeout=15) as response:
        payload = json.loads(response.read().decode("utf-8"))

    results = payload.get("results", [])[:limit]
    movies = []
    for item in results:
        title = item.get("title", "Unknown")
        rating = float(item.get("vote_average", 0.0))
        votes = int(item.get("vote_count", 0))
        popularity = float(item.get("popularity", 0.0))
        reason = f"TMDB popularity {popularity:.1f} • rating {rating:.1f} • {votes:,} votes"
        movies.append(
            {
                "title": title,
                "rating": rating,
                "votes": votes,
                "popularity": popularity,
                "reason": reason,
            }
        )
    return movies


def _fallback_ranked_movies(genre: str, limit: int) -> list[dict]:
    data = FALLBACK_MOVIES.get(genre, [])
    ranked = sorted(
        data,
        key=lambda movie: (movie["popularity"] * 0.55) + (movie["rating"] * 10 * 0.25) + (movie["votes"] / 10000 * 0.20),
        reverse=True,
    )
    return [
        {
            **movie,
            "reason": f"score from popularity {movie['popularity']:.1f}, rating {movie['rating']:.1f}, votes {movie['votes']:,}",
        }
        for movie in ranked[:limit]
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "AI Sentiment API Running",
        "note": "If model files are missing, /predict returns 503 with details."
    }


@app.post("/predict")
def predict(data: PredictRequest):
    text = data.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Input text cannot be empty")
    try:
        return predict_sentiment(text)
    except FileNotFoundError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {error}") from error


@app.get("/popular-movies")
def get_popular_movies(
    genre: str = Query(default="Action"),
    limit: int = Query(default=4, ge=1, le=8),
):
    if genre not in GENRE_ID_MAP:
        raise HTTPException(status_code=400, detail=f"Unsupported genre. Choose one of: {', '.join(GENRE_ID_MAP.keys())}")

    try:
        movies = _fetch_tmdb_movies(genre, limit)
        source = "tmdb-live"
    except (RuntimeError, HTTPError, URLError, TimeoutError, ValueError):
        movies = _fallback_ranked_movies(genre, limit)
        source = "fallback-ranked"

    return {
        "genre": genre,
        "source": source,
        "updated_at": _now_utc_iso(),
        "basis": "TMDB popularity/votes when API key exists; otherwise local weighted ranking.",
        "movies": movies,
    }