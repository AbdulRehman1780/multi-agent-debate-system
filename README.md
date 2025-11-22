# Multi-Agent Debate System (MADS)

A LangGraph-based multi-agent debate system for automated problem-solving using structured debates.

## Team Members
- Meeran Ali (21i-1743)
- Abdul Rehman (21i-1780)
- Taimoor Ali Atta (21i-1754)

## Setup Instructions

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Configure API Key**
- Copy `.env.example` to `.env`
- Add your Groq API key to `.env`

3. **Run the System**

**CLI Version:**
```bash
python src/main.py
```

**Streamlit Interface:**
```bash
streamlit run src/streamlit_app.py
```

## Project Structure
```
mads-project/
├── src/
│   ├── agents/          # Agent definitions
│   ├── tools/           # Evidence tools
│   ├── orchestration/   # LangGraph workflow
│   ├── evaluation/      # Metrics and baselines
│   ├── main.py          # CLI interface
│   └── streamlit_app.py # Web interface
├── tests/               # Test scripts
├── data/                # Mock data
├── results/             # Evaluation outputs
└── requirements.txt
```

## Usage Example
```python
from src.orchestration.debate_graph import run_debate

problem = "How can we reduce traffic congestion in Islamabad?"
result = run_debate(problem)
print(result['final_recommendation'])
```

## Case Study
This system demonstrates multi-agent debate on reducing traffic congestion in Islamabad, with agents proposing and critiquing solutions like:
- Signal optimization
- BRT corridors
- Parking reforms
- Congestion pricing
- Demand-side measures