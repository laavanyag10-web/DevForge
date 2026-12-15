"""AWS resource and architecture monthly cost estimator."""

from __future__ import annotations

from typing import Any, Dict, List


_HOURLY_USD = {
    "ec2": 0.0416,       # t3.medium baseline
    "rds": 0.10,         # db.t3.medium approx
    "elasticache": 0.068,
    "neptune": 0.348,
    "eks": 0.10,
    "alb": 0.0225,
    "ecs": 0.04048,
    "fargate": 0.04048,
}

_FLAT_MONTHLY_USD = {
    "s3": 2.30,
    "dynamodb": 12.50,
    "api_gateway": 3.50,
    "sqs": 0.40,
    "sns": 0.50,
    "bedrock": 35.00,
    "cloudfront": 8.50,
}


class CostAnalyzer:
    """Estimate monthly AWS infrastructure costs from resource definitions."""

    def estimate_resource_cost(self, resource_type: str, usage_metrics: Dict[str, Any] | None = None) -> float:
        """Estimate monthly USD cost for a single AWS resource type."""
        metrics = usage_metrics or {}
        rtype = resource_type.lower().replace("-", "_").replace("aws ", "").replace("amazon ", "").strip()

        if "lambda" in rtype:
            invocations = float(metrics.get("invocations", 1_000_000))
            return round(invocations * 0.0000002, 2)

        for key, rate in _HOURLY_USD.items():
            if key in rtype:
                hours = float(metrics.get("hours", 730))
                count = float(metrics.get("count", 1))
                return round(hours * rate * count, 2)

        for key, flat in _FLAT_MONTHLY_USD.items():
            if key in rtype:
                count = float(metrics.get("count", 1))
                return round(flat * count, 2)

        return 15.0

    def estimate_architecture_cost(self, components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compute an itemized monthly cost breakdown for a list of architecture components."""
        breakdown: List[Dict[str, Any]] = []
        total = 0.0
        for comp in components:
            if isinstance(comp, str):
                service = comp
                metrics: Dict[str, Any] = {}
            else:
                service = str(comp.get("technology") or comp.get("type") or comp.get("name") or "ec2")
                metrics = comp.get("metrics", {})
            cost = self.estimate_resource_cost(service, metrics)
            total += cost
            breakdown.append({"service": service, "cost": cost})

        return {
            "total_monthly_cost": round(total, 2),
            "breakdown": breakdown,
            "currency": "USD",
        }
