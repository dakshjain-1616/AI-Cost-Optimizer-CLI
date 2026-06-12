"""
Report generation module.
Generates comprehensive cost reports combining data from all modules.
"""

from datetime import datetime
from typing import Optional

from neo_cost.cost_tracker import CostTracker
from neo_cost.pricing_db import list_models


class ReportGenerator:
    """Generates comprehensive reports across all NEO modules."""

    def __init__(self):
        self.cost_tracker = CostTracker()

    def generate_full_report(self, days: int = 30) -> dict:
        """Generate a comprehensive report combining all module data."""
        cost_summary = self.cost_tracker.summary(days=days)

        all_models = list_models()
        frontier_models = [m for m in all_models if m["category"] == "frontier"]
        slm_models = [m for m in all_models if m["category"] == "slm"]

        # Calculate potential savings using SLM vs Frontier
        savings_estimate = self._estimate_savings(cost_summary)

        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "period_days": days,
            "cost_analysis": {
                "total_calls": cost_summary["total_calls"],
                "total_tokens": cost_summary["total_tokens"],
                "total_cost": cost_summary["total_cost"],
                "avg_cost_per_call": round(
                    cost_summary["total_cost"] / max(cost_summary["total_calls"], 1), 6
                ),
                "avg_tokens_per_call": round(
                    cost_summary["total_tokens"] / max(cost_summary["total_calls"], 1), 1
                ),
                "input_vs_output_ratio": (
                    round(
                        cost_summary["total_input_cost"]
                        / max(cost_summary["total_output_cost"], 0.000001),
                        2,
                    )
                    if cost_summary["total_output_cost"] > 0
                    else "N/A"
                ),
                "by_model": cost_summary["by_model"],
                "by_project": cost_summary["by_project"],
            },
            "model_inventory": {
                "total_models": len(all_models),
                "frontier_count": len(frontier_models),
                "slm_count": len(slm_models),
                "providers": sorted(set(m["provider"] for m in all_models)),
            },
            "savings_opportunities": savings_estimate,
            "recommendations": self._generate_recommendations(
                cost_summary, savings_estimate
            ),
        }

        return report

    def _estimate_savings(self, cost_summary: dict) -> dict:
        """Estimate potential savings by optimizing model usage."""
        total_cost = cost_summary["total_cost"]

        # If no data, estimate based on hypothetical usage
        if total_cost == 0 and cost_summary["total_calls"] == 0:
            return {
                "current_monthly_cost": 0,
                "estimated_monthly_with_routing": 0,
                "potential_monthly_savings": 0,
                "savings_percentage": 0,
                "note": "No usage data. Start tracking to see personalized savings estimates.",
            }

        # Properly separate frontier costs from SLM costs using PRICING_DB categories
        from neo_cost.pricing_db import PRICING_DB

        frontier_cost = 0.0
        slm_cost = 0.0
        for m in cost_summary["by_model"]:
            model_info = PRICING_DB.get(m["model_id"])
            if model_info and model_info["category"] == "frontier":
                frontier_cost += m["cost"]
            else:
                # Either SLM or unknown model — count as non-frontier
                slm_cost += m["cost"]

        # Estimate that ~60% of frontier calls could use SLM with ~70% savings
        savings = frontier_cost * 0.60 * 0.70  # 60% of calls, 70% savings on those

        return {
            "current_cost": total_cost,
            "estimated_optimized_cost": round(total_cost - savings, 4),
            "potential_savings": round(savings, 4),
            "savings_percentage": round(
                (savings / max(total_cost, 0.001)) * 100, 1
            ),
            "strategy": "Route 60% of simple/medium tasks from frontier to SLM models",
            "estimated_monthly_savings": round(savings, 4),
        }

    def _generate_recommendations(
        self, cost_summary: dict, savings_estimate: dict
    ) -> list:
        """Generate actionable recommendations based on usage patterns."""
        recommendations = []

        # Check if any single model dominates
        if cost_summary["by_model"]:
            top_model = cost_summary["by_model"][0]
            top_pct = (
                top_model["cost"] / max(cost_summary["total_cost"], 0.001) * 100
            )
            if top_pct > 70:
                recommendations.append({
                    "priority": "HIGH",
                    "category": "cost_optimization",
                    "message": (
                        f"Model '{top_model['model_id']}' accounts for "
                        f"{top_pct:.0f}% of total costs ({top_model['cost']}). "
                        "Consider evaluating if all tasks need this model."
                    ),
                })

        # Suggest SLM routing
        if savings_estimate.get("potential_savings", 0) > 0:
            recommendations.append({
                "priority": "MEDIUM",
                "category": "model_routing",
                "message": (
                    f"Potential savings of ${savings_estimate['potential_savings']:.2f} "
                    f"by routing simpler tasks to SLM models. "
                    f"{savings_estimate['strategy']}"
                ),
            })

        # Suggest caching
        recommendations.append({
            "priority": "MEDIUM",
            "category": "caching",
            "message": (
                "Implement prompt caching for repeated system prompts and templates. "
                "Can reduce costs by 40-90% on cacheable queries."
            ),
        })

        # Suggest monitoring
        recommendations.append({
            "priority": "LOW",
            "category": "monitoring",
            "message": (
                "Set up GPU utilization monitoring to identify "
                "underutilized or over-provisioned compute resources."
            ),
        })

        return recommendations