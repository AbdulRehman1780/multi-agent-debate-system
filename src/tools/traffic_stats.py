"""
Mock traffic statistics tool for Islamabad
"""
from langchain.tools import tool
from typing import Dict, Any

# Mock traffic data for Islamabad major roads
TRAFFIC_DATA = {
    "ij_principal_road": {
        "daily_vehicles": 45000,
        "peak_hour_vehicles": 5200,
        "average_speed_kmh": 25,
        "congestion_level": "High (85%)",
        "accidents_per_month": 12
    },
    "kashmir_highway": {
        "daily_vehicles": 52000,
        "peak_hour_vehicles": 6100,
        "average_speed_kmh": 30,
        "congestion_level": "Very High (92%)",
        "accidents_per_month": 18
    },
    "blue_area": {
        "daily_vehicles": 38000,
        "peak_hour_vehicles": 4500,
        "average_speed_kmh": 15,
        "congestion_level": "Severe (95%)",
        "accidents_per_month": 8
    },
    "expressway": {
        "daily_vehicles": 65000,
        "peak_hour_vehicles": 7200,
        "average_speed_kmh": 55,
        "congestion_level": "Moderate (60%)",
        "accidents_per_month": 15
    },
    "city_average": {
        "daily_vehicles": 50000,
        "peak_hour_vehicles": 5500,
        "average_speed_kmh": 28,
        "congestion_level": "High (82%)",
        "accidents_per_month": 13
    }
}

@tool
def get_traffic_statistics(road_name: str = "city_average") -> Dict[str, Any]:
    """
    Get traffic statistics for Islamabad roads.
    
    Args:
        road_name: Name of the road (options: ij_principal_road, kashmir_highway, 
                   blue_area, expressway, city_average)
    
    Returns:
        Dictionary with traffic metrics
    """
    road_key = road_name.lower().replace(" ", "_")
    
    if road_key in TRAFFIC_DATA:
        return {
            "road": road_name,
            "data": TRAFFIC_DATA[road_key],
            "source": "Islamabad Traffic Police 2024 Report (Mock Data)"
        }
    else:
        return {
            "road": road_name,
            "data": TRAFFIC_DATA["city_average"],
            "note": "Specific road not found, returning city average",
            "source": "Islamabad Traffic Police 2024 Report (Mock Data)"
        }