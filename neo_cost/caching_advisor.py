"""
Caching advisor module.
Analyzes prompt patterns for semantic caching opportunities,
provides TTL-based and semantic caching recommendations with
cost savings estimates in dollar amounts.
"""

import hashlib
import math
import time
from datetime import datetime, timedelta
from typing import Optional
from collections import defaultdict


# Simple keyword-based similarity groups for cache eligibility
CACHE_FRIENDLY_PATTERNS = {
    "system_prompt": [
        "you are a", "you are an", "act as", "role", "assistant",
        "system:", "instructions:", "guidelines:",
    ],
    "template": [
        "fill in", "template", "format:", "output format",
        "respond in", "reply with", "use the following",
    ],
    "repetitive": [
        "every day", "daily", "hourly", "each time", "recurring",
        "regularly", "once a", "periodic",
    ],
    "static_data": [
        "documentation for", "policy", "rules", "guidelines",
        "knowledge base", "faq", "manual", "handbook",
    ],
}


class CachingAdvisor:
    """Analyzes prompts and recommends caching strategies to reduce costs."""

    def __init__(self):
        self._cache_store: dict = {}
        self._access_counts: dict = defaultdict(int)
        self._hit_counts: dict = defaultdict(int)
        self._ttl_store: dict = {}

    def _content_hash(self, text: str) -> str:
        """Generate a hash of the content for exact-match caching."""
        return hashlib.md5(text.encode("utf-8")).hexdigest()

    def _compute_similarity(self, text1: str, text2: str) -> float:
        """Compute simple text similarity (Jaccard on word overlap)."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if not words1 or not words2:
            return 0.0
        intersection = words1 & words2
        union = words1 | words2
        return len(intersection) / len(union)

    def _check_pattern_eligibility(self, prompt: str) -> dict:
        """Check if the prompt matches cache-friendly patterns."""
        prompt_lower = prompt.lower()
        matches = {}
        total_score = 0

        for pattern_type, keywords in CACHE_FRIENDLY_PATTERNS.items():
            score = sum(1 for kw in keywords if kw in prompt_lower)
            if score > 0:
                matches[pattern_type] = score
                total_score += score

        return {
            "matched_patterns": matches,
            "total_pattern_score": total_score,
            "is_eligible": total_score >= 1,
        }

    def _estimate_cache_savings(
        self,
        prompt: str,
        strategy: str,
        ttl_hours: int,
        daily_volume: int = 1000,
    ) -> dict:
        """Estimate cost savings from caching."""
        prompt_tokens = int(len(prompt.split()) * 1.3)
        completion_tokens = max(int(prompt_tokens * 0.5), 50)

        # Use average model cost for estimation
        avg_input_price = 2.0  # $/M tokens blended
        avg_output_price = 5.0

        cost_per_call = (prompt_tokens / 1_000_000) * avg_input_price + \
                        (completion_tokens / 1_000_000) * avg_output_price

        # Cache effectiveness varies by strategy
        strategy_mult = {
            "exact_match": 0.15,      # 15% of calls are exact repeats
            "semantic": 0.25,          # 25% are semantically similar
            "prompt_caching": 0.40,    # 40% prefix reuse
            "ttl_based": 0.20,         # 20% cached within TTL
        }

        cache_rate = strategy_mult.get(strategy, 0.20)
        daily_cached = daily_volume * cache_rate
        daily_savings = daily_cached * cost_per_call
        monthly_savings = daily_savings * 30
        yearly_savings = daily_savings * 365

        return {
            "prompt_tokens_per_call": prompt_tokens,
            "cost_per_call": round(cost_per_call, 6),
            "estimated_daily_volume": daily_volume,
            "cache_hit_rate_pct": cache_rate * 100,
            "daily_cached_calls": int(daily_cached),
            "cost_per_cached_call": round(cost_per_call * 0.1, 6),  # 90% reduction
            "daily_savings": round(daily_savings * 0.9, 4),  # 90% of cached cost saved
            "monthly_savings": round(daily_savings * 30 * 0.9, 4),
            "yearly_savings": round(daily_savings * 365 * 0.9, 4),
        }

    def analyze(
        self,
        prompt: str,
        ttl_hours: Optional[int] = None,
        daily_volume: int = 1000,
    ) -> dict:
        """Analyze a prompt and return caching recommendations."""
        if ttl_hours is None:
            ttl_hours = 24

        pattern_check = self._check_pattern_eligibility(prompt)
        prompt_hash = self._content_hash(prompt)
        prompt_tokens = int(len(prompt.split()) * 1.3)

        # Determine recommended strategy
        if pattern_check["is_eligible"]:
            recommended_strategy = "prompt_caching"
            conf_score = min(pattern_check["total_pattern_score"] / 5.0, 1.0)
        elif prompt_tokens > 50:
            recommended_strategy = "semantic"
            conf_score = 0.6
        else:
            recommended_strategy = "exact_match"
            conf_score = 0.8

        # Check if exact match exists in cache
        cache_hit = prompt_hash in self._cache_store
        if cache_hit:
            cached_at = self._cache_store[prompt_hash].get("cached_at")
            if cached_at:
                age_hours = (datetime.utcnow() - cached_at).total_seconds() / 3600
                cache_fresh = age_hours < ttl_hours
            else:
                cache_fresh = True
        else:
            cache_fresh = False

        # Store for tracking
        self._access_counts[prompt_hash] += 1
        if cache_hit:
            self._hit_counts[prompt_hash] += 1

        # Savings estimates for different strategies
        strategies = {}
        for strat in ["exact_match", "semantic", "prompt_caching", "ttl_based"]:
            strategies[strat] = self._estimate_cache_savings(
                prompt, strat, ttl_hours, daily_volume
            )

        return {
            "prompt_length_tokens": prompt_tokens,
            "prompt_hash": prompt_hash,
            "pattern_analysis": pattern_check,
            "recommended_strategy": recommended_strategy,
            "recommendation_confidence": round(conf_score, 2),
            "ttl_hours": ttl_hours,
            "cache_hit_available": cache_hit and cache_fresh,
            "access_count": self._access_counts[prompt_hash],
            "strategies": strategies,
            "savings_estimate": strategies[recommended_strategy]["monthly_savings"],
            "recommendation": (
                f"Use '{recommended_strategy}' caching "
                f"(confidence: {conf_score:.0%}). "
                f"Estimated monthly savings: "
                f"${strategies[recommended_strategy]['monthly_savings']:.2f}"
            ),
        }

    def cache_prompt(self, prompt: str, response: Optional[str] = None) -> str:
        """Store a prompt in the cache."""
        prompt_hash = self._content_hash(prompt)
        self._cache_store[prompt_hash] = {
            "prompt_hash": prompt_hash,
            "prompt_preview": prompt[:100],
            "cached_at": datetime.utcnow(),
            "response": response,
        }
        return prompt_hash

    def get_cache_stats(self) -> dict:
        """Get cache statistics."""
        total_accesses = sum(self._access_counts.values())
        total_hits = sum(self._hit_counts.values())
        hit_rate = (total_hits / total_accesses * 100) if total_accesses > 0 else 0

        return {
            "total_prompts_analyzed": len(self._access_counts),
            "total_accesses": total_accesses,
            "total_cache_hits": total_hits,
            "cache_hit_rate_pct": round(hit_rate, 1),
            "cached_prompts": len(self._cache_store),
        }