"""
Policy and best practices database
"""
from langchain.tools import tool
from typing import Dict, Any

POLICY_DATABASE = {
    "brt_best_practices": {
        "successful_cities": ["Lahore", "Peshawar", "Bogota", "Curitiba"],
        "key_factors": [
            "Dedicated lanes with physical barriers",
            "Pre-board fare collection",
            "Integration with existing transit",
            "Political commitment and funding"
        ],
        "common_failures": [
            "Inadequate enforcement of dedicated lanes",
            "Poor integration with feeder services",
            "Insufficient capacity planning"
        ]
    },
    "congestion_pricing": {
        "successful_cities": ["London", "Singapore", "Stockholm"],
        "key_factors": [
            "Strong public transit alternatives",
            "Clear revenue allocation plan",
            "Gradual implementation",
            "Exemptions for essential services"
        ],
        "challenges": [
            "Public resistance to new charges",
            "Equity concerns for low-income residents",
            "Technology infrastructure costs"
        ]
    },
    "smart_traffic_systems": {
        "successful_cities": ["Barcelona", "Dubai", "Seoul"],
        "key_factors": [
            "Real-time data integration",
            "Adaptive signal timing",
            "Public information systems",
            "Multi-modal coordination"
        ],
        "roi_timeline": "2-3 years for positive returns"
    }
}

@tool
def query_policy_info(topic: str) -> Dict[str, Any]:
    """
    Query policy database for best practices and case studies.
    
    Args:
        topic: Policy topic (brt_best_practices, congestion_pricing, 
               smart_traffic_systems)
    
    Returns:
        Dictionary with policy information and case studies
    """
    topic_key = topic.lower().replace(" ", "_")
    
    if topic_key in POLICY_DATABASE:
        return {
            "topic": topic,
            "information": POLICY_DATABASE[topic_key],
            "source": "International Transport Policy Database (Mock Data)"
        }
    else:
        return {
            "error": f"Topic '{topic}' not found",
            "available_topics": list(POLICY_DATABASE.keys())
        }