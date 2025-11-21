# backend/models.py

from pydantic import BaseModel
from typing import List, Optional, Dict


class UserEvent(BaseModel):
    user_id: str
    item_id: str
    event_type: str  # "view", "click", "like", "dislike", etc.
    timestamp: Optional[float] = None


class Feedback(BaseModel):
    user_id: str
    item_id: str
    reward: float  # +1, -1, or any scalar


class RecommendRequest(BaseModel):
    user_id: str
    context: Optional[str] = None  # optional: "I feel like sci-fi today"
    top_k: int = 5


class Item(BaseModel):
    item_id: str
    title: str
    description: str
    category: str


class Recommendation(BaseModel):
    item: Item
    score: float
    explanation: str


class RecommendResponse(BaseModel):
    user_id: str
    recommendations: List[Recommendation]
