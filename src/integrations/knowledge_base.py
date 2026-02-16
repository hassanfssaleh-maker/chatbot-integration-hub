"""Mock knowledge base search integration.

Simulates a KB similar to the one managed in Boost.AI at DNB,
where articles cover common customer questions about banking services.
"""

from typing import Any

from src.integrations.base import BaseIntegration
from src.logger import get_logger, log_event

logger = get_logger(__name__)

# Mock knowledge base articles
_ARTICLES: list[dict[str, Any]] = [
    {
        "id": "KB001",
        "title": "How to reset your online banking password",
        "content": (
            "Go to the login page and click 'Forgot password'. Enter your "
            "national ID number and follow the instructions sent to your "
            "registered email. You can also reset via BankID."
        ),
        "category": "authentication",
        "tags": ["password", "login", "reset", "bankid"],
    },
    {
        "id": "KB002",
        "title": "Understanding your credit card statement",
        "content": (
            "Your monthly statement includes all transactions, the minimum "
            "payment due, the payment deadline, and accumulated interest. "
            "Statements are available as PDF in the app under 'Documents'."
        ),
        "category": "credit_card",
        "tags": ["statement", "credit card", "payment", "pdf"],
    },
    {
        "id": "KB003",
        "title": "How to apply for a home loan",
        "content": (
            "Start your application in the app or on our website. You will "
            "need: proof of income (last 3 months), tax return, information "
            "about the property, and your current debts. Processing takes "
            "1-3 business days."
        ),
        "category": "loans",
        "tags": ["loan", "mortgage", "home", "application"],
    },
    {
        "id": "KB004",
        "title": "Setting up automatic payments (AvtaleGiro)",
        "content": (
            "Log in to online banking, go to 'Payments', then 'Automatic "
            "payments'. Enter the company's AvtaleGiro agreement number and "
            "your account. The payment will be deducted automatically each month."
        ),
        "category": "payments",
        "tags": ["avtalegiro", "automatic", "payment", "recurring"],
    },
    {
        "id": "KB005",
        "title": "Reporting a lost or stolen card",
        "content": (
            "Call our 24/7 emergency line immediately to block the card. "
            "You can also block it instantly in the mobile app under "
            "'Cards' > 'Block card'. A replacement card will be sent within "
            "5 business days."
        ),
        "category": "cards",
        "tags": ["lost", "stolen", "block", "card", "emergency"],
    },
]


class KnowledgeBaseIntegration(BaseIntegration):
    """Searches a mock knowledge base and returns relevant articles."""

    name: str = "knowledge_base"

    async def execute(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Search the knowledge base using the user's message as query.

        Args:
            payload: Must contain 'message' with the search query.

        Returns:
            Matching articles sorted by relevance.
        """
        try:
            query = payload.get("message", "").lower()
            if not query:
                return self.handle_error(
                    ValueError("Empty search query"),
                    context=payload,
                )

            results = self._search(query)

            log_event(
                logger,
                "Knowledge base search completed",
                query=query,
                results_count=len(results),
            )

            return {"status": "success", "data": {"articles": results, "total": len(results)}}
        except Exception as exc:
            return self.handle_error(exc, context=payload)

    def _search(self, query: str) -> list[dict[str, Any]]:
        """Score and rank articles against the query.

        Args:
            query: Lowercased search string.

        Returns:
            List of matching articles with relevance scores, highest first.
        """
        scored: list[tuple[int, dict[str, Any]]] = []

        query_words = set(query.split())

        for article in _ARTICLES:
            score = 0
            title_lower = article["title"].lower()
            content_lower = article["content"].lower()

            for word in query_words:
                if word in title_lower:
                    score += 3  # Title matches are weighted higher
                if word in content_lower:
                    score += 1
                if word in article.get("tags", []):
                    score += 2

            if score > 0:
                scored.append((score, article))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {**article, "relevance_score": score}
            for score, article in scored
        ]
