# backend/recommender.py

from typing import List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from .config import EMBEDDING_MODEL_NAME, TOP_K
from .storage import Storage
from .models import RecommendRequest, RecommendResponse, Recommendation, Item


class Recommender:
    def __init__(self, storage: Storage):
        self.storage = storage
        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)

        # Precompute item embeddings
        self.item_ids: List[str] = []
        self.item_embeddings = None
        self._build_item_embeddings()

    def _build_item_embeddings(self):
        items = self.storage.get_all_items()
        self.item_ids = list(items.keys())
        texts = [
            f"{items[item_id].title}. {items[item_id].description}. Category: {items[item_id].category}"
            for item_id in self.item_ids
        ]
        self.item_embeddings = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

    def recommend(self, req: RecommendRequest) -> RecommendResponse:
        items = self.storage.get_all_items()

        # Build user embedding based on:
        # 1. Optional context text
        # 2. User's liked items (simple example)
        user_texts = []

        if req.context:
            user_texts.append(req.context)

        user_events = self.storage.get_user_events(req.user_id)
        liked_item_ids = [e.item_id for e in user_events if e.event_type in ("like", "click")]

        for item_id in liked_item_ids:
            item = items.get(item_id)
            if item:
                user_texts.append(f"{item.title}. {item.description}. Category: {item.category}")

        if not user_texts:
            # Cold-start: generic preference (or just use context if given)
            user_texts = ["Recommend popular and diverse items."] if not req.context else [req.context]

        user_embedding = self.model.encode(" ".join(user_texts), convert_to_numpy=True, normalize_embeddings=True)

        # Compute similarity
        sims = cosine_similarity(user_embedding.reshape(1, -1), self.item_embeddings)[0]

        # Apply user-item bias (from feedback)
        adjusted_scores = []
        for idx, item_id in enumerate(self.item_ids):
            bias = self.storage.get_user_item_bias(req.user_id, item_id)
            adjusted_scores.append(sims[idx] + bias)
        adjusted_scores = np.array(adjusted_scores)

        # Get top-k
        top_k = min(req.top_k or TOP_K, len(self.item_ids))
        top_indices = adjusted_scores.argsort()[::-1][:top_k]

        recommendations: List[Recommendation] = []
        for i in top_indices:
            item_id = self.item_ids[i]
            item = items[item_id]
            base_score = float(sims[i])
            final_score = float(adjusted_scores[i])

            explanation = self._build_explanation(
                item=item,
                base_score=base_score,
                final_score=final_score,
                user_liked_items=[items[iid].title for iid in liked_item_ids if iid in items],
                context=req.context,
                bias=self.storage.get_user_item_bias(req.user_id, item_id),
            )

            recommendations.append(
                Recommendation(
                    item=item,
                    score=final_score,
                    explanation=explanation,
                )
            )

        return RecommendResponse(user_id=req.user_id, recommendations=recommendations)

    @staticmethod
    def _build_explanation(
        item: Item,
        base_score: float,
        final_score: float,
        user_liked_items: List[str],
        context: str,
        bias: float,
    ) -> str:
        reasons = []

        if user_liked_items:
            reasons.append(
                f"similar to items you've interacted with: {', '.join(user_liked_items[:3])}"
            )

        if context:
            reasons.append(f"matches your current interest/context: “{context}”")

        if abs(bias) > 0.01:
            if bias > 0:
                reasons.append("boosted due to your positive feedback on similar items")
            else:
                reasons.append("penalized slightly due to your negative feedback on similar items")

        if not reasons:
            reasons.append("ranked highly by content similarity")

        return (
            f"Recommended because it is {', and '.join(reasons)}. "
            f"(base similarity score: {base_score:.3f}, adjusted score: {final_score:.3f})"
        )
