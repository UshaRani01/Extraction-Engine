from __future__ import annotations

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from app.core.config import settings
from app.schemas.verification import PolicyViolation
from app.services.llm_client import llm_client


class PolicyRAGService:
    def __init__(self) -> None:
        self.client: QdrantClient | None = None
        self.collection = settings.qdrant_collection
        try:
            self.client = QdrantClient(url=settings.qdrant_url)
            self._ensure_collection()
        except Exception:
            self.client = None

    def _ensure_collection(self) -> None:
        if not self.client:
            return
        collections = self.client.get_collections().collections
        names = {c.name for c in collections}
        if self.collection not in names:
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(size=8, distance=Distance.COSINE),
            )

    def _embed(self, text: str) -> list[float]:
        # Lightweight deterministic embedding placeholder.
        base = [0.0] * 8
        for i, ch in enumerate(text.encode("utf-8")[:256]):
            base[i % 8] += (ch % 31) / 31.0
        return base

    def upsert_policies(self, policies: list[str]) -> int:
        if not self.client:
            return 0
        points: list[PointStruct] = []
        for idx, policy in enumerate(policies, start=1):
            points.append(
                PointStruct(
                    id=idx,
                    vector=self._embed(policy),
                    payload={"text": policy},
                )
            )
        if points:
            self.client.upsert(collection_name=self.collection, points=points)
        return len(points)

    def evaluate(self, context_text: str) -> list[PolicyViolation]:
        if not self.client:
            return []
        hits = self.client.search(
            collection_name=self.collection,
            query_vector=self._embed(context_text),
            limit=3,
        )
        if not hits:
            return []

        policy_texts = [str(h.payload.get("text", "")) for h in hits]
        prompt = (
            "Given invoice verification context and policies, return JSON {violations:[{policy_id, reason}]}.\n"
            f"Context:\n{context_text[:6000]}\nPolicies:\n" + "\n".join(policy_texts)
        )
        data = llm_client.generate_json(prompt, fallback={"violations": []})

        violations: list[PolicyViolation] = []
        for item in data.get("violations", []):
            policy_id = str(item.get("policy_id", "policy"))
            reason = str(item.get("reason", "Potential policy concern."))
            violations.append(PolicyViolation(policy_id=policy_id, reason=reason))
        return violations


rag_service = PolicyRAGService()
