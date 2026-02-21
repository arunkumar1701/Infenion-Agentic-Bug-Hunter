from typing import TypedDict, List, Optional, Dict, Any

class BugHunterState(TypedDict):
    """
    Represents the shared state flowing through the agent pipeline.
    """
    
    # Input Data
    code_id: str
    code: str
    context: str
    
    # Intermediate Processed Data
    normalized_code: str
    line_numbered_code: str
    mcp_matches: Optional[str]  # Docs found by MCP
    mcp_docs_text: str          # Combined docs text
    
    # Detection Results
    detected_lines: List[int]  # Changed from single int to list
    confidence_score: float
    internal_reasoning: str
    
    # Validation Results
    validation_passed: bool
    
    # Explanation
    bug_explanation: str
    
    # Final Output
    final_result: Dict[str, Any]
    output_ready: bool
