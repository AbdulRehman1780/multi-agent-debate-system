"""
Evaluation metrics for debate quality
"""
from typing import Dict, List
import re
from collections import Counter
import numpy as np

def calculate_metrics(result: Dict) -> Dict:
    """
    Calculate evaluation metrics for debate output
    
    Metrics:
    1. Solution Diversity: Number of unique solutions mentioned
    2. Evidence Usage: Count of tool/data references
    3. Argument Length: Average tokens per agent response
    4. Critique Depth: Number of specific concerns raised
    """
    metrics = {}
    
    # Extract all agent responses
    all_responses = []
    for p in result.get('proposals', []):
        all_responses.append(p['content'])
    for c in result.get('critiques', []):
        all_responses.append(c['content'])
    for r in result.get('rebuttals', []):
        all_responses.append(r['content'])
    
    # 1. Solution Diversity
    solution_keywords = [
        'brt', 'bus rapid transit', 'signal', 'traffic light',
        'parking', 'congestion pricing', 'carpool', 'smart traffic',
        'metro', 'bike lane', 'pedestrian', 'public transport'
    ]
    
    mentioned_solutions = set()
    for response in all_responses:
        response_lower = response.lower()
        for keyword in solution_keywords:
            if keyword in response_lower:
                mentioned_solutions.add(keyword)
    
    metrics['solution_diversity'] = len(mentioned_solutions)
    metrics['unique_solutions'] = list(mentioned_solutions)
    
    # 2. Evidence Usage
    evidence_patterns = [
        r'\d+,?\d*\s*(?:vehicles|cars|commuters)',
        r'\$\d+[\d,]*(?:\s*million)?',
        r'\d+%',
        r'\d+\s*km',
        r'according to',
        r'data shows',
        r'statistics indicate'
    ]
    
    evidence_count = 0
    for response in all_responses:
        for pattern in evidence_patterns:
            evidence_count += len(re.findall(pattern, response.lower()))
    
    metrics['evidence_references'] = evidence_count
    
    # 3. Argument Length (average words per response)
    word_counts = [len(response.split()) for response in all_responses]
    metrics['avg_response_length'] = int(np.mean(word_counts)) if word_counts else 0
    metrics['total_words'] = sum(word_counts)
    
    # 4. Critique Depth
    critique_keywords = [
        'however', 'but', 'concern', 'issue', 'problem', 'challenge',
        'limitation', 'risk', 'fail', 'overlook', 'unrealistic'
    ]
    
    critique_depth = 0
    for c in result.get('critiques', []):
        content_lower = c['content'].lower()
        for keyword in critique_keywords:
            critique_depth += content_lower.count(keyword)
    
    metrics['critique_depth_score'] = critique_depth
    
    # 5. Final Recommendation Quality
    recommendation = result.get('final_recommendation', '')
    
    # Check for key components
    has_phased_plan = any(word in recommendation.lower() for word in ['phase', 'stage', 'first', 'then', 'next'])
    has_metrics = bool(re.search(r'\d+%|\d+\s*(?:vehicles|reduction|improvement)', recommendation))
    has_costs = bool(re.search(r'\$\d+', recommendation))
    
    metrics['recommendation_completeness'] = {
        'has_phased_plan': has_phased_plan,
        'has_metrics': has_metrics,
        'has_costs': has_costs,
        'length_words': len(recommendation.split())
    }
    
    return metrics

def print_metrics(metrics: Dict):
    """Pretty print metrics"""
    print("\n" + "="*80)
    print("EVALUATION METRICS")
    print("="*80)
    
    print(f"\n📊 Solution Diversity: {metrics['solution_diversity']} unique solutions")
    print(f"   Solutions mentioned: {', '.join(metrics['unique_solutions'])}")
    
    print(f"\n📈 Evidence Usage: {metrics['evidence_references']} evidence references")
    
    print(f"\n💬 Argument Quality:")
    print(f"   Average response length: {metrics['avg_response_length']} words")
    print(f"   Total words: {metrics['total_words']}")
    
    print(f"\n🔍 Critique Depth Score: {metrics['critique_depth_score']}")
    
    print(f"\n✅ Recommendation Completeness:")
    comp = metrics['recommendation_completeness']
    print(f"   Phased plan: {'✓' if comp['has_phased_plan'] else '✗'}")
    print(f"   Includes metrics: {'✓' if comp['has_metrics'] else '✗'}")
    print(f"   Includes costs: {'✓' if comp['has_costs'] else '✗'}")
    print(f"   Length: {comp['length_words']} words")
    
    print("="*80)