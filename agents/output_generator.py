import pandas as pd
from .base_agent import BaseAgent
from typing import Dict, Any, List

class OutputGeneratorAgent(BaseAgent):
    """
    Formats and exports the final results.
    """
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        self.log_step("Generating final output")
        
        lines = state.get('detected_lines', [])
        lines_str = " ".join(map(str, lines)) if lines else ""
        
        explanation = state.get('bug_explanation', '')
        if explanation:
            explanation = explanation.replace(',', ';').replace('"', '').strip()
            
        result = {
            "ID": state.get('code_id'),
            "Bug Line": lines_str,
            "Explanation": explanation
        }
        
        state['final_result'] = result
        state['output_ready'] = True
        
        return state
