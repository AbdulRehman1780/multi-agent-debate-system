"""
Main CLI interface for MADS
"""
import sys
from orchestration.debate_graph import run_debate
from config import GROQ_API_KEY
import json
from datetime import datetime

def save_results(result: dict, filename: str = None):
    """Save debate results to file"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results/debate_{timestamp}.json"
    
    import os
    os.makedirs("results", exist_ok=True)
    
    with open(filename, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"\nResults saved to: {filename}")

def print_debate_log(debate_log: list):
    """Pretty print debate log"""
    print("\n" + "="*80)
    print("DEBATE TRANSCRIPT")
    print("="*80)
    for entry in debate_log:
        print(entry)
    print("="*80)

def validate_problem(problem: str) -> bool:
    """Check if problem is about traffic in an urban context"""
    traffic_keywords = [
        'traffic', 'congestion', 'transport', 'road', 'vehicle', 'commute',
        'mobility', 'transit', 'highway', 'intersection', 'public transport',
        'bottleneck', 'gridlock', 'traffic jam', 'traffic flow', 'urban mobility'
    ]
    return any(keyword in problem.lower() for keyword in traffic_keywords)

def extract_city(problem: str) -> str:
    """Extract city name from problem statement"""
    # This is a simple implementation - can be enhanced with NLP
    common_cities = ['islamabad', 'karachi', 'lahore', 'peshawar', 'quetta', 'faisalabad']
    words = problem.lower().split()
    for i, word in enumerate(words):
        if word in ['in', 'at'] and i + 1 < len(words):
            next_word = words[i+1].rstrip('?.,!')
            if next_word in common_cities:
                return next_word.title()
    return 'the city'  # Default if no city is mentioned

def main():
    """Run MADS from command line"""
    
    # Check API key
    if not GROQ_API_KEY:
        print("ERROR: GROQ_API_KEY not found in environment variables")
        print("Please set your API key in the .env file")
        sys.exit(1)
    
    print("="*80)
    print("Multi-Agent Debate System (MADS)")
    print("Urban Traffic Congestion Problem Solver")
    print("="*80)
    
    # Get problem from user or use default
    if len(sys.argv) > 1:
        problem = " ".join(sys.argv[1:])
    else:
        print("\nPlease provide a traffic-related problem. For example:")
        print("  python main.py 'How to reduce traffic in Karachi?'")
        print("  python main.py 'What are solutions for traffic congestion in Lahore?'")
        print("\nUsing default problem...")
        problem = "How can we reduce traffic congestion in Islamabad?"
    
    if not validate_problem(problem):
        print("\nError: The problem should be related to urban traffic or transportation.")
        print("Example valid problems:")
        print("- How to reduce traffic congestion in Karachi?")
        print("- What are solutions for improving public transport in Lahore?")
        print("- How can we reduce traffic jams in the city center?")
        sys.exit(1)
    
    city = extract_city(problem)
    print(f"\nProblem: {problem}")
    print(f"Analyzing traffic solutions for {city}...")
    print("\nStarting debate... (this may take 2-3 minutes)\n")
    
    try:
        # Run the debate with the problem and extracted city
        result = run_debate(problem)
        
        # Print results
        print_debate_log(result['debate_log'])
        
        print("\n" + "="*80)
        print("FINAL RECOMMENDATION")
        print("="*80)
        print(result['final_recommendation'])
        print("="*80)
        
        # Save results
        save_results(result)
        
        print("\n✅ Debate completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during debate: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()