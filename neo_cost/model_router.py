"""
Intelligent model routing module.
Classifies task complexity and recommends SLM vs Frontier LLM
with cost/quality tradeoff scoring and token budget estimation.
"""

import re
import math
from typing import Optional

from neo_cost.pricing_db import PRICING_DB, calculate_call_cost, get_model_info, list_models


# Keywords for task classification
SIMPLE_KEYWORDS = [
    "summarize", "summarise", "translate", "paraphrase", "rewrite",
    "extract", "format", "list", "sort", "categorize",
    "what is", "tell me", "define", "explain briefly",
    "yes/no", "true/false", "classify", "label",
    "simple", "basic", "quick", "short",
]

COMPLEX_KEYWORDS = [
    "analyze", "analysis", "compare", "contrast", "evaluate",
    "diagnose", "debug", "troubleshoot", "investigate",
    "comprehensive", "detailed", "in-depth", "thorough",
    "multiple steps", "step by step", "plausible", "reasoning",
    "chain of thought", "why", "how does", "mechanism",
    "pros and cons", "tradeoff", "trade-off",
]

CREATIVE_KEYWORDS = [
    "write", "compose", "create", "generate", "draft",
    "story", "poem", "essay", "article", "blog", "content",
    "marketing", "advertisement", "ad", "campaign",
    "brainstorm", "idea", "creative", "imaginative",
    "metaphor", "analogy", "narrative",
]

CODE_KEYWORDS = [
    "code", "function", "class", "algorithm", "implement",
    "refactor", "optimize", "bug", "fix", "error",
    "syntax", "api", "endpoint", "route", "database",
    "docker", "deploy", "config", "configuration",
    "pipeline", "workflow", "automation",
    "javascript", "python", "rust", "go", "typescript",
]


class ModelRouter:
    """Routes tasks to optimal models based on complexity and cost analysis."""

    def __init__(self):
        self.frontier_models = {
            k: v for k, v in PRICING_DB.items() if v["category"] == "frontier"
        }
        self.slm_models = {
            k: v for k, v in PRICING_DB.items() if v["category"] == "slm"
        }

    def classify_task(self, prompt: str) -> dict:
        """Classify a task by complexity and type."""
        prompt_lower = prompt.lower()

        simple_score = sum(1 for kw in SIMPLE_KEYWORDS if kw in prompt_lower)
        complex_score = sum(1 for kw in COMPLEX_KEYWORDS if kw in prompt_lower)
        creative_score = sum(1 for kw in CREATIVE_KEYWORDS if kw in prompt_lower)
        code_score = sum(1 for kw in CODE_KEYWORDS if kw in prompt_lower)

        # Token count as complexity indicator
        token_estimate = len(prompt.split()) * 1.3  # rough estimate

        # Determine primary type
        scores = {
            "simple": simple_score,
            "complex": complex_score,
            "creative": creative_score,
            "code": code_score,
        }
        primary_type = max(scores, key=scores.get)
        if max(scores.values()) == 0:
            primary_type = "simple"

        # Determine complexity level
        if code_score >= 2 or complex_score >= 3 or token_estimate > 500:
            complexity = "high"
        elif complex_score >= 1 or creative_score >= 2 or token_estimate > 150:
            complexity = "medium"
        else:
            complexity = "low"

        return {
            "primary_type": primary_type,
            "complexity": complexity,
            "scores": scores,
            "token_estimate": int(token_estimate),
        }

    def _cost_quality_score(self, model_id: str, task_info: dict) -> float:
        """Score a model for a given task (lower = better for the task)."""
        info = get_model_info(model_id)
        if not info:
            return float("inf")

        tokens = task_info["token_estimate"]
        input_cost = (tokens / 1_000_000) * info["input_price_per_mtok"]
        output_cost = (tokens / 1_000_000) * info["output_price_per_mtok"]
        cost = input_cost + output_cost

        # Quality multipliers based on task type and model capability
        is_frontier = info["category"] == "frontier"
        quality_mult = 1.0

        if task_info["complexity"] == "high":
            quality_mult = 0.5 if is_frontier else 2.0
        elif task_info["complexity"] == "medium":
            quality_mult = 0.8 if is_frontier else 1.0
        else:
            quality_mult = 1.5 if is_frontier else 0.6

        # Code tasks favor frontier models
        if task_info["primary_type"] == "code":
            quality_mult *= 0.7 if is_frontier else 1.5

        # Creative tasks are neutral
        if task_info["primary_type"] == "creative":
            quality_mult *= 1.0

        # Higher score = better fit (cost-adjusted quality)
        if cost == 0:
            return 0 if is_frontier else 10
        return (10.0 / (cost * 1_000_000 + 0.001)) * quality_mult

    def estimate_token_budget(self, prompt: str, task_info: dict) -> dict:
        """Estimate token budget for the task."""
        prompt_tokens = int(len(prompt.split()) * 1.3)
        complexity_mult = {"low": 1.0, "medium": 2.0, "high": 3.5}
        type_mult = {"simple": 1.0, "complex": 2.5, "creative": 2.0, "code": 2.0}

        estimated_completion = int(
            prompt_tokens
            * complexity_mult.get(task_info["complexity"], 1.0)
            * type_mult.get(task_info["primary_type"], 1.0)
        )

        return {
            "prompt_tokens_estimate": prompt_tokens,
            "completion_tokens_estimate": estimated_completion,
            "total_tokens_estimate": prompt_tokens + estimated_completion,
        }

    def route(
        self,
        prompt: str,
        estimated_tokens: Optional[int] = None,
        preferred_slm: Optional[str] = None,
        preferred_frontier: Optional[str] = None,
    ) -> dict:
        """Route a task to the best model."""
        task_info = self.classify_task(prompt)

        if estimated_tokens:
            task_info["token_estimate"] = estimated_tokens

        token_budget = self.estimate_token_budget(prompt, task_info)

        # Score all candidate models
        all_candidates = {}
        for mid in PRICING_DB:
            score = self._cost_quality_score(mid, task_info)
            all_candidates[mid] = score

        # Score SLM candidates
        slm_candidates = {
            mid: score
            for mid, score in all_candidates.items()
            if PRICING_DB[mid]["category"] == "slm"
        }
        # Use preferred_slm if provided and valid
        if preferred_slm and preferred_slm in slm_candidates:
            best_slm = preferred_slm
        else:
            best_slm = max(slm_candidates, key=slm_candidates.get) if slm_candidates else "gpt-4o-mini"

        # Score Frontier candidates
        frontier_candidates = {
            mid: score
            for mid, score in all_candidates.items()
            if PRICING_DB[mid]["category"] == "frontier"
        }
        # Use preferred_frontier if provided and valid
        if preferred_frontier and preferred_frontier in frontier_candidates:
            best_frontier = preferred_frontier
        else:
            best_frontier = (
                max(frontier_candidates, key=frontier_candidates.get)
                if frontier_candidates
                else "gpt-4o"
            )

        # Routing decision logic
        if task_info["complexity"] == "high" and task_info["primary_type"] in ("complex", "code"):
            recommendation = best_frontier
            reasoning = (
                f"Task classified as '{task_info['primary_type']}' with "
                f"'{task_info['complexity']}' complexity. "
                f"Requires advanced reasoning/capability — recommending frontier model."
            )
        elif task_info["complexity"] == "low" and task_info["primary_type"] in ("simple",):
            recommendation = best_slm
            reasoning = (
                f"Task classified as '{task_info['primary_type']}' with "
                f"'{task_info['complexity']}' complexity. "
                f"SLM is sufficient, saving ~{self._cost_diff_pct(best_slm, best_frontier, token_budget):.0f}% cost."
            )
        else:
            # Medium complexity — SLM with frontier fallback
            recommendation = best_slm
            slm_cost = calculate_call_cost(
                best_slm,
                token_budget["prompt_tokens_estimate"],
                token_budget["completion_tokens_estimate"],
            )
            frontier_cost = calculate_call_cost(
                best_frontier,
                token_budget["prompt_tokens_estimate"],
                token_budget["completion_tokens_estimate"],
            )
            savings = (
                (1 - slm_cost["total_cost"] / max(frontier_cost["total_cost"], 0.0001))
                * 100
            )

            reasoning = (
                f"Task classified as '{task_info['primary_type']}' with "
                f"'{task_info['complexity']}' complexity. "
                f"Using SLM ({best_slm}) saves ~{savings:.0f}% vs frontier "
                f"({best_frontier}). Upgrade to frontier if quality is insufficient."
            )

        slm_cost = calculate_call_cost(
            best_slm,
            token_budget["prompt_tokens_estimate"],
            token_budget["completion_tokens_estimate"],
        )
        frontier_cost = calculate_call_cost(
            best_frontier,
            token_budget["prompt_tokens_estimate"],
            token_budget["completion_tokens_estimate"],
        )

        # If preferred models are explicitly provided, override recommendation
        if preferred_frontier and preferred_frontier in frontier_candidates:
            recommendation = best_frontier
            reasoning = (
                f"Task classified as '{task_info['primary_type']}' with "
                f"'{task_info['complexity']}' complexity. "
                f"Using preferred frontier model ({best_frontier}) per user preference."
            )
        elif preferred_slm and preferred_slm in slm_candidates:
            recommendation = best_slm
            reasoning = (
                f"Task classified as '{task_info['primary_type']}' with "
                f"'{task_info['complexity']}' complexity. "
                f"Using preferred SLM ({best_slm}) per user preference."
            )

        return {
            "recommendation": recommendation,
            "reasoning": reasoning,
            "task_classification": task_info,
            "token_budget": token_budget,
            "best_slm": {
                "model_id": best_slm,
                "estimated_cost": slm_cost["total_cost"],
                "details": get_model_info(best_slm),
            },
            "best_frontier": {
                "model_id": best_frontier,
                "estimated_cost": frontier_cost["total_cost"],
                "details": get_model_info(best_frontier),
            },
            "cost_comparison": {
                "slm_cost": slm_cost["total_cost"],
                "frontier_cost": frontier_cost["total_cost"],
                "savings_with_slm": round(
                    frontier_cost["total_cost"] - slm_cost["total_cost"], 8
                ),
            },
        }

    def _cost_diff_pct(
        self, slm_id: str, frontier_id: str, token_budget: dict
    ) -> float:
        slm_cost = calculate_call_cost(
            slm_id,
            token_budget["prompt_tokens_estimate"],
            token_budget["completion_tokens_estimate"],
        )
        frontier_cost = calculate_call_cost(
            frontier_id,
            token_budget["prompt_tokens_estimate"],
            token_budget["completion_tokens_estimate"],
        )
        if frontier_cost["total_cost"] == 0:
            return 0
        return (1 - slm_cost["total_cost"] / frontier_cost["total_cost"]) * 100