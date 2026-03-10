from typing import List
from repo_badges.core import BadgeInfo

class ScoreEngine:
    """Calculates repository health score based on earned badges."""

    def calculate_score(self, badges: List[BadgeInfo]) -> float:
        """
        Simple weighted scoring for production readiness.
        CI and Tests are weighted heavier than documentation.
        """
        weights = {
            "ci": 25,
            "tests": 25,
            "lint": 15,
            "license": 10,
            "docs": 10,
            "docker": 10,
            "release": 5
        }

        total_weight = sum(weights.values())
        earned_score = 0.0

        for badge in badges:
            weight = weights.get(badge.name, 0)
            if badge.earned:
                earned_score += weight

        # Normalize to 100
        return (earned_score / total_weight) * 100 if total_weight > 0 else 0
