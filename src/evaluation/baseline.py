"""
Single-agent baseline for comparison
"""
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import sys
from pathlib import Path

# Add project root to Python path
project_root = str(Path(__file__).parent.parent.parent.absolute())
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.config import GROQ_API_KEY, MODEL_NAME

SINGLE_AGENT_PROMPT = """You are an urban planning expert tasked with solving traffic congestion in Islamabad.

Analyze the problem and provide a comprehensive solution that includes:
1. Specific interventions to reduce traffic congestion
2. Implementation timeline and phases
3. Cost estimates
4. Expected impact and success metrics
5. Potential challenges and mitigation strategies

Be practical, evidence-based, and consider multiple stakeholder perspectives."""

def run_single_agent_baseline(problem: str) -> str:
    """
    Run single-agent baseline for comparison
    
    Args:
        problem: Problem statement
    
    Returns:
        Single agent's response
    """
    llm = ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model_name=MODEL_NAME,
        temperature=0.5
    )
    
    messages = [
        SystemMessage(content=SINGLE_AGENT_PROMPT),
        HumanMessage(content=f"Problem: {problem}\n\nProvide your comprehensive solution:")
    ]
    
    response = llm.invoke(messages)
    return response.content

def compare_with_baseline(debate_result: dict) -> dict:
    """
    Compare multi-agent debate with single-agent baseline
    
    Args:
        debate_result: Result from run_debate()
    
    Returns:
        Comparison dictionary
    """
    baseline_response = run_single_agent_baseline(debate_result['problem'])
    
    # Simple comparison metrics
    debate_length = len(debate_result['final_recommendation'].split())
    baseline_length = len(baseline_response.split())
    
    # Count solution types mentioned
    solution_keywords = ['brt', 'signal', 'parking', 'pricing', 'carpool', 'smart', 'metro']
    
    debate_solutions = sum(1 for kw in solution_keywords if kw in debate_result['final_recommendation'].lower())
    baseline_solutions = sum(1 for kw in solution_keywords if kw in baseline_response.lower())
    
    return {
        'baseline_response': baseline_response,
        'comparison': {
            'debate_length': debate_length,
            'baseline_length': baseline_length,
            'debate_solution_variety': debate_solutions,
            'baseline_solution_variety': baseline_solutions,
            'debate_used_multiple_perspectives': len(debate_result['proposals']) + len(debate_result['critiques']) > 0
        }
    }