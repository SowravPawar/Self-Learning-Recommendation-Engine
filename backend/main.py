# backend/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .storage import Storage
from .recommender import Recommender
from .feedback import FeedbackEngine
from .models import UserEvent, RecommendRequest, RecommendResponse, Feedback, Item
from typing import Dict, List

app = FastAPI(
    title="Self-Learning Recommendation Engine",
    description="Hybrid recommender with explainability and feedback loop",
    version="0.1.0",
)

# CORS for Streamlit / other frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

storage = Storage()
recommender = Recommender(storage)
feedback_engine = FeedbackEngine(storage)


@app.get("/items", response_model=List[Item])
def list_items():
    """List all available items."""
    return list(storage.get_all_items().values())


@app.post("/event")
def track_event(event: UserEvent):
    """Track user behavior event (view, click, like, etc.)."""
    storage.add_user_event(event)
    return {"status": "ok"}


@app.post("/recommend", response_model=RecommendResponse)
def recommend(req: RecommendRequest):
    """Get recommendations for a user."""
    return recommender.recommend(req)


@app.post("/feedback")
def feedback(fb: Feedback):
    """
    Apply reward/penalty for a recommendation.
    Example: reward = +1 (liked), -1 (disliked).
    """
    feedback_engine.apply_feedback(fb)
    return {"status": "updated", "user_id": fb.user_id, "item_id": fb.item_id}
