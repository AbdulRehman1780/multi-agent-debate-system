"""
Base agent class for MADS
"""
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from typing import List, Dict
import sys
sys.path.append('..')
from config import GROQ_API_KEY, MODEL_NAME

class BaseAgent:
    def __init__(self, role: str, system_prompt: str, temperature: float = 0.7):
        self.role = role
        self.system_prompt = system_prompt
        self.llm = ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model_name=MODEL_NAME,
            temperature=temperature
        )
        self.memory = []
    
    def generate_response(self, context: str, tools_output: Dict = None) -> str:
        """Generate response based on context and available tools"""
        messages = [SystemMessage(content=self.system_prompt)]
        
        # Add tool output if available
        if tools_output:
            tool_context = self._format_tool_output(tools_output)
            context = f"{context}\n\nAvailable Evidence:\n{tool_context}"
        
        messages.append(HumanMessage(content=context))
        
        response = self.llm.invoke(messages)
        self.memory.append({
            "context": context,
            "response": response.content
        })
        
        return response.content
    
    def _format_tool_output(self, tools_output: Dict) -> str:
        """Format tool outputs for agent consumption"""
        formatted = []
        for tool_name, output in tools_output.items():
            formatted.append(f"[{tool_name}]: {output}")
        return "\n".join(formatted)
    
    def get_memory(self) -> List[Dict]:
        """Retrieve agent's conversation memory"""
        return self.memory