from langgraph.graph import StateGraph, END
from .state import BugHunterState
from agents.input_processor import InputProcessorAgent
from agents.bug_detector import BugDetectorAgent
from agents.bug_validator import BugValidatorAgent
from agents.bug_explainer import BugExplainerAgent
from agents.output_generator import OutputGeneratorAgent
from utils.logger import logger

def create_bug_hunter_graph(llm, mcp_client):
    """
    Constructs the LangGraph workflow for bug hunting.
    
    Args:
        llm: Configured LLM instance
        mcp_client: Configured MCP client instance
        
    Returns:
        Compiled runnable graph
    """
    logger.info("Building LangGraph workflow...")
    
    # Initialize Agents
    input_processor = InputProcessorAgent(llm, mcp_client)
    bug_detector = BugDetectorAgent(llm, mcp_client)
    bug_validator = BugValidatorAgent(llm, mcp_client)
    bug_explainer = BugExplainerAgent(llm, mcp_client)
    output_generator = OutputGeneratorAgent(llm, mcp_client)
    
    # Create Graph
    workflow = StateGraph(BugHunterState)
    
    # Add Nodes (wrap agent execute methods)
    workflow.add_node("input_processor", lambda state: input_processor.execute(state))
    workflow.add_node("bug_detector", lambda state: bug_detector.execute(state))
    workflow.add_node("bug_validator", lambda state: bug_validator.execute(state))
    workflow.add_node("bug_explainer", lambda state: bug_explainer.execute(state))
    workflow.add_node("output_generator", lambda state: output_generator.execute(state))
    
    # Define Flow
    workflow.set_entry_point("input_processor")
    
    workflow.add_edge("input_processor", "bug_detector")
    workflow.add_edge("bug_detector", "bug_validator")
    
    # Logic for validation failure
    def validation_router(state):
        if state.get('validation_passed', False):
            return "proceed"
        else:
            # Simple version: proceed anyway but maybe log/mark it
            # Or retry logic could go here
            logger.warning("Validation failed - proceeding to explanation (could implement retry)")
            return "proceed"
            
    workflow.add_conditional_edges(
        "bug_validator",
        validation_router,
        {
            "proceed": "bug_explainer",
            # "retry": "bug_detector" # Not implementing retry loops for this version to avoid infinite loops
        }
    )
    
    workflow.add_edge("bug_explainer", "output_generator")
    workflow.add_edge("output_generator", END)
    
    logger.info("Workflow built successfully")
    return workflow.compile()
