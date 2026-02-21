import pandas as pd
from typing import Dict, Any
from .base_agent import BaseAgent

class InputProcessorAgent(BaseAgent):
    """
    Processes raw input data:
    1. Normalizes code formatting
    2. Adds explicitly printed line numbers
    3. Prepares context for detection
    """
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        self.log_step(f"Processing input for ID: {state.get('code_id', 'unknown')}")
        
        raw_code = state.get('code', '')
        
        if not raw_code:
            self.logger.warning("Empty code received")
            return state
            
        # Add line numbers
        numbered_code = self._add_line_numbers(raw_code)
        
        # Update state with processed data
        state['line_numbered_code'] = numbered_code
        state['normalized_code'] = raw_code.strip()
        
        self.log_step("Code processed and line numbers added")
        return state
        
    def _add_line_numbers(self, code: str) -> str:
        """
        Adds 1-based line numbers to each line of code.
        Format: "  1 | code..."
        """
        lines = code.split('\n')
        numbered_lines = []
        
        for i, line in enumerate(lines, 1):
           
            numbered_lines.append(f"{i:3d} | {line}")
            
        return '\n'.join(numbered_lines)
