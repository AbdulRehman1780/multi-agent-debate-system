"""
Complete evaluation script
"""
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Add project root to Python path
project_root = str(Path(__file__).parent.parent.absolute())
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.orchestration.debate_graph import run_debate
from src.evaluation.metrics import calculate_metrics
from src.evaluation.baseline import compare_with_baseline

def print_metrics(metrics):
    """Print evaluation metrics in a readable format"""
    print("\n" + "="*80)
    print("EVALUATION METRICS")
    print("="*80)
    
    print(f"\nSolution Diversity: {metrics['solution_diversity']} unique solutions mentioned")
    print(f"Unique Solutions: {', '.join(metrics['unique_solutions'])}")
    
    print(f"\nEvidence Usage: {metrics['evidence_references']} data/statistical references")
    
    print(f"\nResponse Length:")
    print(f"- Average words per response: {metrics['avg_response_length']}")
    print(f"- Total words in debate: {metrics['total_words']}")
    
    print(f"\nCritique Depth: {metrics['critique_depth_score']} critical points raised")
    
    print("\nRecommendation Quality:")
    print(f"- Has phased plan: {metrics['recommendation_completeness']['has_phased_plan']}")
    print(f"- Includes metrics: {metrics['recommendation_completeness']['has_metrics']}")
    print(f"- Includes cost estimates: {metrics['recommendation_completeness']['has_costs']}")
    print(f"- Length: {metrics['recommendation_completeness']['length_words']} words")

def main():
    """Run complete evaluation"""
    
    print("="*80)
    print("MADS EVALUATION SCRIPT")
    print("="*80)
    
    problem = "How can we reduce traffic congestion in Islamabad?"
    
    print(f"\nProblem: {problem}")
    print("\nRunning multi-agent debate...")
    
    # Run debate
    debate_result = run_debate(problem)
    
    print("\n✅ Debate completed")
    
    # Calculate metrics
    print("\nCalculating metrics...")
    metrics = calculate_metrics(debate_result)
    print_metrics(metrics)
    
    # Compare with baseline
    print("\nRunning single-agent baseline for comparison...")
    comparison = compare_with_baseline(debate_result)
    
    print("\n" + "="*80)
    print("COMPARISON: Multi-Agent vs Single-Agent")
    print("="*80)
    print(f"\nDebate recommendation length: {comparison['comparison']['debate_length']} words")
    print(f"Baseline response length: {comparison['comparison']['baseline_length']} words")
    print(f"\nDebate solution variety: {comparison['comparison']['debate_solution_variety']} solution types")
    print(f"Baseline solution variety: {comparison['comparison']['baseline_solution_variety']} solution types")
    print(f"\nDebate used multiple perspectives: {comparison['comparison']['debate_used_multiple_perspectives']}")
    
    print("\n" + "="*80)
    print("BASELINE RESPONSE")
    print("="*80)
    print(comparison['baseline_response'])
    print("="*80)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    import os
    os.makedirs("results", exist_ok=True)
    
    eval_results = {
        'timestamp': timestamp,
        'problem': problem,
        'metrics': metrics,
        'comparison': comparison['comparison'],
        'debate_recommendation': debate_result['final_recommendation'],
        'baseline_response': comparison['baseline_response']
    }
    
    filename = f"results/evaluation_{timestamp}.json"
    with open(filename, 'w') as f:
        json.dump(eval_results, f, indent=2)
    
    print(f"\n✅ Evaluation results saved to: {filename}")

if __name__ == "__main__":
    main()