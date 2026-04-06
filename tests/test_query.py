"""Tests for the retrieval service — decay scoring and reranking."""

import math
import time

import pytest

from app.services.retrieval import freshness_score, popularity_score


class TestFreshnessScore:
    """Verify exponential decay behavior."""

    def test_just_accessed_is_fresh(self):
        """A document accessed right now should have freshness ≈ 1.0."""
        score = freshness_score(last_accessed=time.time(), half_life_days=30.0)
        assert score == pytest.approx(1.0, abs=0.01)

    def test_half_life_decay(self):
        """A document last accessed exactly half_life_days ago should score ≈ 0.5."""
        half_life = 30.0
        last_access = time.time() - (half_life * 86_400)
        score = freshness_score(last_accessed=last_access, half_life_days=half_life)
        assert score == pytest.approx(0.5, abs=0.01)

    def test_double_half_life_decay(self):
        """After 2× half-life, freshness should be ≈ 0.25."""
        half_life = 30.0
        last_access = time.time() - (2 * half_life * 86_400)
        score = freshness_score(last_accessed=last_access, half_life_days=half_life)
        assert score == pytest.approx(0.25, abs=0.01)

    def test_very_old_document(self):
        """A document from 1 year ago should have near-zero freshness."""
        last_access = time.time() - (365 * 86_400)
        score = freshness_score(last_accessed=last_access, half_life_days=30.0)
        assert score < 0.01

    def test_future_timestamp_clamps(self):
        """Future timestamps should clamp to freshness = 1.0 (no negative decay)."""
        future = time.time() + 86_400
        score = freshness_score(last_accessed=future, half_life_days=30.0)
        assert score == pytest.approx(1.0, abs=0.01)


class TestPopularityScore:
    """Verify log-normalised popularity scoring."""

    def test_zero_access_zero_max(self):
        """Both zero should return 0.0 (no division error)."""
        assert popularity_score(access_count=0, max_count=0) == 0.0

    def test_max_access_gets_one(self):
        """The document with max access count should score 1.0."""
        score = popularity_score(access_count=100, max_count=100)
        assert score == pytest.approx(1.0, abs=0.001)

    def test_zero_access_nonzero_max(self):
        """A document with 0 accesses in a batch with accessed documents."""
        score = popularity_score(access_count=0, max_count=50)
        assert score == pytest.approx(0.0, abs=0.001)

    def test_mid_range_access(self):
        """Popularity should be between 0 and 1 for mid-range counts."""
        score = popularity_score(access_count=10, max_count=100)
        assert 0.0 < score < 1.0

    def test_logarithmic_compression(self):
        """
        Verify logarithmic compression: doubling access count should NOT
        double the score (sublinear growth).
        """
        s1 = popularity_score(access_count=50, max_count=100)
        s2 = popularity_score(access_count=100, max_count=200)
        # Both should be similar due to log compression
        assert abs(s1 - s2) < 0.3


class TestCompositeScoring:
    """Verify that the composite scoring formula produces expected rankings."""

    def test_fresh_beats_stale_at_similar_similarity(self):
        """
        Given two documents with similar cosine similarity,
        the recently accessed one should rank higher.
        """
        from app.core.config import get_settings
        settings = get_settings()

        now = time.time()
        sim = 0.85

        # Fresh document
        fresh_freshness = freshness_score(now, settings.DECAY_HALF_LIFE_DAYS)
        # Stale document (60 days old access)
        stale_freshness = freshness_score(now - 60 * 86_400, settings.DECAY_HALF_LIFE_DAYS)

        fresh_final = settings.ALPHA_SIMILARITY * sim + settings.BETA_FRESHNESS * fresh_freshness
        stale_final = settings.ALPHA_SIMILARITY * sim + settings.BETA_FRESHNESS * stale_freshness

        assert fresh_final > stale_final

    def test_very_relevant_stale_can_still_rank_high(self):
        """
        A highly relevant but moderately stale document can still beat a
        poorly relevant but fresh document (similarity dominates).
        """
        from app.core.config import get_settings
        settings = get_settings()

        now = time.time()

        # Highly relevant but stale (45 days — 1.5 half-lives)
        high_sim = 0.95
        stale_fresh = freshness_score(now - 45 * 86_400, settings.DECAY_HALF_LIFE_DAYS)
        score_a = settings.ALPHA_SIMILARITY * high_sim + settings.BETA_FRESHNESS * stale_fresh

        # Very low relevance but fresh
        low_sim = 0.20
        new_fresh = freshness_score(now, settings.DECAY_HALF_LIFE_DAYS)
        score_b = settings.ALPHA_SIMILARITY * low_sim + settings.BETA_FRESHNESS * new_fresh

        assert score_a > score_b, (
            f"Highly relevant stale ({score_a:.3f}) should beat "
            f"low relevance fresh ({score_b:.3f})"
        )

