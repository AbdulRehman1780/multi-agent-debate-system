"""
Evaluation module for MADS
"""
from .metrics import calculate_metrics
from .baseline import run_single_agent_baseline

__all__ = ['calculate_metrics', 'run_single_agent_baseline']