"""
Base Agent class - Abstract interface for all agents.
Ensures single-responsibility and deterministic output.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
import logging


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the bug hunter system.
    
    Each agent must implement the process() method which defines
    its single core responsibility.
    """
    
    def __init__(self, name: str, logger: logging.Logger = None):
        """
        Initialize the base agent.
        
        Args:
            name: Name of the agent for logging purposes
            logger: Optional logger instance
        """
        self.name = name
        self.logger = logger or logging.getLogger(name)
    
    @abstractmethod
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process input data and return results.
        
        This is the single responsibility method that each agent must implement.
        
        Args:
            data: Input data dictionary
            
        Returns:
            Dict containing processed results
            
        Raises:
            Exception: If processing fails
        """
        pass
    
    def log_info(self, message: str):
        """Log informational message."""
        self.logger.info(f"[{self.name}] {message}")
    
    def log_error(self, message: str):
        """Log error message."""
        self.logger.error(f"[{self.name}] {message}")
    
    def log_debug(self, message: str):
        """Log debug message."""
        self.logger.debug(f"[{self.name}] {message}")
