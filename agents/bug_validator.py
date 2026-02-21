from typing import Dict, Any
from .base_agent import BaseAgent

class BugValidatorAgent(BaseAgent):
    """
    Validates the detected bug.
    Simple logic: checks if confidence is high enough.
    Could be expanded to double-check with a second LLM pass.
    """
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        self.log_step("Validating bug detection")
        
        confidence = state.get('confidence_score', 0.0)
        lines = state.get('detected_lines', [])
        
        # Simple threshold validation
        # In a real system, might re-prompt LLM if confidence is low
        threshold = 0.5
        
        if confidence >= threshold and len(lines) > 0:
            state['validation_passed'] = True
            self.log_step("Validation passed")
        else:
            state['validation_passed'] = False
            state['detected_lines'] = [] # Clear so output is blank
            self.logger.warning(f"Validation failed (Confidence: {confidence}, Lines: {lines})")
        
        return state
