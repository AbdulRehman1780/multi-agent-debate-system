"""
Cost estimation tool for traffic solutions
"""
from langchain.tools import tool
from typing import Dict, Any

# Cost estimates in USD (approximate)
SOLUTION_COSTS = {
    "signal_optimization": {
        "per_intersection": 15000,
        "setup_time_months": 2,
        "annual_maintenance": 2000,
        "expected_congestion_reduction": "10-15%"
    },
    "brt_corridor": {
        "per_km": 15000000,
        "setup_time_months": 24,
        "annual_maintenance": 500000,
        "expected_congestion_reduction": "25-35%"
    },
    "parking_reform": {
        "policy_implementation": 50000,
        "enforcement_annual": 200000,
        "setup_time_months": 6,
        "expected_congestion_reduction": "5-10%"
    },
    "congestion_pricing": {
        "infrastructure_setup": 5000000,
        "annual_operations": 800000,
        "setup_time_months": 12,
        "expected_congestion_reduction": "20-30%"
    },
    "smart_traffic_system": {
        "citywide_implementation": 8000000,
        "annual_maintenance": 600000,
        "setup_time_months": 18,
        "expected_congestion_reduction": "15-25%"
    },
    "carpooling_incentives": {
        "program_setup": 100000,
        "annual_subsidies": 300000,
        "setup_time_months": 3,
        "expected_congestion_reduction": "5-8%"
    }
}

@tool
def calculate_solution_cost(solution_type: str, scale: str = "medium") -> Dict[str, Any]:
    """
    Calculate cost estimates for traffic congestion solutions.
    
    Args:
        solution_type: Type of solution (signal_optimization, brt_corridor, 
                      parking_reform, congestion_pricing, smart_traffic_system,
                      carpooling_incentives)
        scale: Implementation scale (small, medium, large)
    
    Returns:
        Dictionary with cost breakdown and estimates
    """
    solution_key = solution_type.lower().replace(" ", "_")
    
    if solution_key not in SOLUTION_COSTS:
        return {
            "error": f"Solution type '{solution_type}' not found",
            "available_solutions": list(SOLUTION_COSTS.keys())
        }
    
    base_costs = SOLUTION_COSTS[solution_key]
    
    # Scale multipliers
    scale_multipliers = {
        "small": 0.5,
        "medium": 1.0,
        "large": 2.0
    }
    
    multiplier = scale_multipliers.get(scale.lower(), 1.0)
    
    return {
        "solution": solution_type,
        "scale": scale,
        "cost_breakdown": {
            k: v * multiplier if isinstance(v, (int, float)) else v 
            for k, v in base_costs.items()
        },
        "total_5year_cost": sum(
            v * multiplier for v in base_costs.values() 
            if isinstance(v, (int, float))
        ),
        "source": "World Bank Urban Transport Cost Database (Mock Data)"
    }