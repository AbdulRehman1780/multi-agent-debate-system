"""
LangGraph-based debate orchestration
"""
from typing import TypedDict, List, Dict, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
import operator
import sys
sys.path.append('..')

from agents.proposer import ProposerAgent
from agents.critic import CriticAgent
from agents.juror import JurorAgent
from tools.traffic_stats import get_traffic_statistics
from tools.cost_calculator import calculate_solution_cost
from tools.policy_database import query_policy_info
from config import NUM_PROPOSERS, NUM_CRITICS, CONTEXT_WINDOW_SIZE

# Define the state structure
class DebateState(TypedDict):
    problem: str
    round: int
    proposals: Annotated[List[Dict], operator.add]
    critiques: Annotated[List[Dict], operator.add]
    rebuttals: Annotated[List[Dict], operator.add]
    tool_outputs: Dict
    final_recommendation: str
    debate_log: Annotated[List[str], operator.add]

# Initialize agents
proposers = [ProposerAgent(i) for i in range(NUM_PROPOSERS)]
critics = [CriticAgent(i) for i in range(NUM_CRITICS)]
juror = JurorAgent()

# Available tools
TOOLS = {
    "traffic_stats": get_traffic_statistics,
    "cost_calculator": calculate_solution_cost,
    "policy_database": query_policy_info
}

def extract_city(problem: str) -> str:
    """Extract city name from problem statement"""
    # This is a simplified version - can be enhanced with NLP
    common_cities = ['islamabad', 'karachi', 'lahore', 'peshawar', 'quetta', 'faisalabad', 'rawalpindi']
    words = problem.lower().split()
    for i, word in enumerate(words):
        if word in ['in', 'at'] and i + 1 < len(words):
            next_word = words[i+1].rstrip('?.,!')
            if next_word in common_cities:
                return next_word.lower()
    return 'islamabad'  # Default to Islamabad if no city is mentioned

def gather_tool_evidence(state: DebateState) -> DebateState:
    """Gather evidence from tools before debate starts"""
    tool_outputs = {}
    
    # Extract city from problem
    city = extract_city(state['problem'])
    tool_outputs['city'] = city
    
    # Try to get city-specific data, fall back to default if not available
    try:
        # Get traffic statistics for the city
        city_traffic = get_traffic_statistics.invoke({
            "city": city,
            "road_name": "city_average"
        })
        tool_outputs["city_traffic"] = city_traffic
    except Exception as e:
        print(f"Warning: Could not get city traffic data for {city}. Using default data.")
        tool_outputs["city_traffic"] = {
            "average_speed": "25-35 km/h",
            "congestion_level": "High",
            "peak_hours": "8:00-10:30 AM, 5:00-8:00 PM",
            "note": f"Default data used - specific data for {city} not available"
        }
    
    try:
        # Get main road statistics
        main_road = f"{city}_main_road" if city != 'islamabad' else 'kashmir_highway'
        main_road_data = get_traffic_statistics.invoke({
            "city": city,
            "road_name": main_road
        })
        tool_outputs["main_road"] = main_road_data
    except Exception as e:
        print(f"Warning: Could not get main road data for {city}. Using default data.")
        tool_outputs["main_road"] = {
            "road_name": f"Main road in {city}",
            "average_speed": "20-30 km/h",
            "congestion_level": "Very High",
            "note": f"Default data used - specific data for {city} not available"
        }
    
    # Get policy information (with fallback to general policies if city-specific not available)
    try:
        policies = query_policy_info.invoke({
            "city": city,
            "category": "transportation"
        })
        tool_outputs["policies"] = policies
    except Exception as e:
        print(f"Warning: Could not get policy data for {city}. Using general policies.")
        tool_outputs["policies"] = {
            "public_transport": "General public transport policies apply",
            "traffic_management": "Standard traffic management strategies recommended",
            "note": f"Default policies used - specific policies for {city} not available"
        }
    
    tool_outputs["brt_cost"] = calculate_solution_cost.invoke({
        "solution_type": "brt_corridor",
        "scale": "medium"
    })
    tool_outputs["signal_cost"] = calculate_solution_cost.invoke({
        "solution_type": "signal_optimization",
        "scale": "medium"
    })
    
    # Get policy best practices
    tool_outputs["brt_practices"] = query_policy_info.invoke({"topic": "brt_best_practices"})
    
    state["tool_outputs"] = tool_outputs
    state["debate_log"].append("=== Evidence Gathering Phase ===")
    state["debate_log"].append(f"Gathered {len(tool_outputs)} evidence sources")
    
    return state

def proposer_round(state: DebateState) -> DebateState:
    """Round 1: Proposers generate solutions"""
    state["debate_log"].append("\n=== ROUND 1: PROPOSALS ===")
    
    # Get city from tool outputs (default to 'the city' if not found)
    city = state['tool_outputs'].get('city', 'the city')
    
    # Format context for proposers
    context = f"""Problem Statement: {state['problem']}

Available Evidence:
{_format_tool_outputs(state['tool_outputs'])}

Your task: Propose a comprehensive solution to reduce traffic congestion in {city}. 
Be specific about implementation steps, expected outcomes, and resource requirements.
Consider the unique aspects of {city}'s urban landscape and transportation needs."""

    proposals = []
    for i, proposer in enumerate(proposers):
        response = proposer.generate_response(context, state['tool_outputs'])
        proposals.append({
            "agent": f"Proposer_{i}",
            "content": response,
            "round": 1
        })
        state["debate_log"].append(f"\n[Proposer {i}]:\n{response}")
    
    state["proposals"] = proposals
    state["round"] = 1
    return state

def critic_round(state: DebateState) -> DebateState:
    """Round 2: Critics evaluate proposals"""
    state["debate_log"].append("\n=== ROUND 2: CRITIQUES ===")
    
    # Format context with limited visibility (only recent proposals)
    proposals_text = "\n\n".join([
        f"Proposal by {p['agent']}:\n{p['content']}" 
        for p in state['proposals'][-CONTEXT_WINDOW_SIZE:]
    ])
    
    context = f"""Problem Statement: {state['problem']}

Proposals to evaluate:
{proposals_text}

Available Evidence:
{_format_tool_outputs(state['tool_outputs'])}

Your task: Critically evaluate these proposals. Identify weaknesses, unrealistic assumptions, 
hidden costs, implementation challenges, and equity concerns. Be specific and constructive."""

    critiques = []
    for i, critic in enumerate(critics):
        response = critic.generate_response(context, state['tool_outputs'])
        critiques.append({
            "agent": f"Critic_{i}",
            "content": response,
            "round": 2
        })
        state["debate_log"].append(f"\n[Critic {i}]:\n{response}")
    
    state["critiques"] = critiques
    state["round"] = 2
    return state

def rebuttal_round(state: DebateState) -> DebateState:
    """Round 3: Proposers respond to critiques"""
    state["debate_log"].append("\n=== ROUND 3: REBUTTALS ===")
    
    # Format context with proposals and critiques
    critiques_text = "\n\n".join([
        f"Critique by {c['agent']}:\n{c['content']}" 
        for c in state['critiques'][-CONTEXT_WINDOW_SIZE:]
    ])
    
    context = f"""Problem Statement: {state['problem']}

Your original proposal:
{state['proposals'][0]['content'] if state['proposals'] else 'N/A'}

Critiques received:
{critiques_text}

Available Evidence:
{_format_tool_outputs(state['tool_outputs'])}

Your task: Respond to the critiques. Address valid concerns, refine your proposal, 
acknowledge limitations, and strengthen weak points with evidence."""

    rebuttals = []
    for i, proposer in enumerate(proposers):
        response = proposer.generate_response(context, state['tool_outputs'])
        rebuttals.append({
            "agent": f"Proposer_{i}",
            "content": response,
            "round": 3
        })
        state["debate_log"].append(f"\n[Proposer {i} Rebuttal]:\n{response}")
    
    state["rebuttals"] = rebuttals
    state["round"] = 3
    return state

def juror_decision(state: DebateState) -> DebateState:
    """Final: Juror synthesizes recommendation"""
    state["debate_log"].append("\n=== FINAL: JUROR DECISION ===")
    
    # Juror sees FULL debate transcript
    full_context = f"""Problem Statement: {state['problem']}

COMPLETE DEBATE TRANSCRIPT:

{_format_debate_history(state)}

Available Evidence:
{_format_tool_outputs(state['tool_outputs'])}

Your task: Synthesize a final recommendation. Consider all proposals, critiques, and rebuttals.
Provide a balanced, evidence-based recommendation with:
1. Primary recommendation (what to implement)
2. Justification based on debate evidence
3. Phased implementation plan
4. Risk mitigation strategies
5. Success metrics

Be specific and actionable."""

    recommendation = juror.generate_response(full_context, state['tool_outputs'])
    state["final_recommendation"] = recommendation
    state["debate_log"].append(f"\n[JUROR RECOMMENDATION]:\n{recommendation}")
    
    return state

def _format_tool_outputs(tool_outputs: Dict) -> str:
    """Format tool outputs for agent consumption"""
    formatted = []
    for name, output in tool_outputs.items():
        formatted.append(f"[{name}]: {output}")
    return "\n".join(formatted)

def _format_debate_history(state: DebateState) -> str:
    """Format complete debate history"""
    history = []
    
    history.append("PROPOSALS:")
    for p in state.get('proposals', []):
        history.append(f"  {p['agent']}: {p['content'][:200]}...")
    
    history.append("\nCRITIQUES:")
    for c in state.get('critiques', []):
        history.append(f"  {c['agent']}: {c['content'][:200]}...")
    
    history.append("\nREBUTTALS:")
    for r in state.get('rebuttals', []):
        history.append(f"  {r['agent']}: {r['content'][:200]}...")
    
    return "\n".join(history)

def create_debate_graph() -> StateGraph:
    """Create the debate workflow graph"""
    workflow = StateGraph(DebateState)
    
    # Add nodes
    workflow.add_node("gather_evidence", gather_tool_evidence)
    workflow.add_node("propose", proposer_round)
    workflow.add_node("critique", critic_round)
    workflow.add_node("rebuttal", rebuttal_round)
    workflow.add_node("decide", juror_decision)
    
    # Define edges
    workflow.set_entry_point("gather_evidence")
    workflow.add_edge("gather_evidence", "propose")
    workflow.add_edge("propose", "critique")
    workflow.add_edge("critique", "rebuttal")
    workflow.add_edge("rebuttal", "decide")
    workflow.add_edge("decide", END)
    
    return workflow.compile()

def run_debate(problem: str) -> Dict:
    """Run a complete debate"""
    graph = create_debate_graph()
    
    initial_state = {
        "problem": problem,
        "round": 0,
        "proposals": [],
        "critiques": [],
        "rebuttals": [],
        "tool_outputs": {},
        "final_recommendation": "",
        "debate_log": []
    }
    
    result = graph.invoke(initial_state)
    
    return {
        "problem": problem,
        "final_recommendation": result["final_recommendation"],
        "debate_log": result["debate_log"],
        "proposals": result["proposals"],
        "critiques": result["critiques"],
        "rebuttals": result["rebuttals"]
    }