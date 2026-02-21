from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from utils.logger import logger

class BaseAgent(ABC):
    """
    Abstract base class for all agents in the pipeline.
    """
    
    def __init__(self, llm=None, mcp_client=None):
        self.llm = llm
        self.mcp_client = mcp_client
        self.logger = logger
    
    @abstractmethod
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's logic.
        
        Args:
            state: The current state of the workflow
            
        Returns:
            Updated state dictionary
        """
        pass
    
    def log_step(self, message: str):
        """Helper to log agent progress"""
        self.logger.info(f"[{self.__class__.__name__}] {message}")
