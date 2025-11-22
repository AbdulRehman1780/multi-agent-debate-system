"""
Configuration settings for MADS
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "llama-3.1-70b-versatile")

# Debate Configuration
NUM_PROPOSERS = 2
NUM_CRITICS = 2
DEBATE_ROUNDS = 3
MAX_TOKENS = 1000
TEMPERATURE_PROPOSER = 0.7
TEMPERATURE_CRITIC = 0.6
TEMPERATURE_JUROR = 0.3

# Context Configuration
CONTEXT_WINDOW_SIZE = 2  # Number of previous turns visible to agents

# Evaluation Configuration
EVALUATION_METRICS = [
    "factuality",
    "diversity",
    "coherence",
    "feasibility"
]