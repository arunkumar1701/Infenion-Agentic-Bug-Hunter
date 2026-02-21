from typing import Dict, Any, List
from .base_agent import BaseAgent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import json

class BugDetectorAgent(BaseAgent):
    """
    Identifies the single most critical buggy line using LLM and MCP documentation.
    """
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        self.log_step("Detecting bugs")
        
        code = state.get('code', '')
        numbered_code = state.get('line_numbered_code', '')
        
        # 1. Query MCP server for relevant documentation
        docs = []
        if self.mcp_client:
            self.log_step("Querying MCP server for documentation...")
            # Search using code as query
            results = self.mcp_client.search_documents(code, top_k=5)
            docs = [r['text'] for r in results]
            state['mcp_matches'] = results  # Store for later use
        else:
            self.logger.warning("MCP Client not available, skipping documentation lookup")
        
        docs_text = "\n\n".join(docs)
        
        # 2. Analyze with LLM
        prompt_text = """
        You are an expert C++ Bug Hunter for the RDI API (SmartRDI).
        
        Your task is to identify the SINGLE most critical bug in the provided code.
        
        RELEVANT DOCUMENTATION (from Vector Database):
        {docs}
        
        CODE TO ANALYZE:
        {numbered_code}
        
        INSTRUCTIONS:
        1. Analyze the code line-by-line against the provided documentation patterns.

        2. The code provided has line numbers (e.g., "  1 | ..."). USE THESE 1-BASED NUMBERS.
        3. Look for common issues/bugs like:
           - Parameter range violations (e.g., vForce > vForceRange)
           - Incorrect API call ordering (e.g., usage before initialization)
           - Improper lifecycle management (RDI_BEGIN / RDI_END)
           - Type mismatches or incorrect function names
           
        4. CRITICAL: Identify the ROOT CAUSE and all INDEPENDENT bugs.
           - If a global setting (e.g. Line 1) makes subsequent lines invalid; flag ONLY the setting (Line 1).
           - If multiple lines have the SAME independent error; flag BOTH lines.
           - If the code structure is inverted (e.g. RDI_END() appears before RDI_BEGIN()); flag the line where the inversion is first obvious.
        5. API CHAIN REASONING (Selection vs Execution):
           - API chains often follow a pattern: [Component] -> [Setup/Selection] -> [Terminal Action].
           - Selection calls (e.g. .iMeas(), .vForce()) only configure the hardware but do NOT trigger it.
           - Terminal calls (e.g. .execute(), .read(), .burst()) trigger the configured setup.
           - CRITICAL: A terminal call like .read() often BOTH triggers execution AND retrieves data.
           - Do NOT assume .execute() is the only way to run a chain unless the documentation explicitly says so for that component.
           - If a chain includes a measurement selection, analyze if .read() is a logically valid terminator for "Measure and Return".
        6. DOCUMENTATION PRIORITY:
           - The RELEVANT DOCUMENTATION is the absolute source of truth.
           - Look for 'examples' in the docs to see which terminal calls are paired with which setups.
           - Analyze the WHOLE context (entire chain across lines) before deciding if a line is buggy.
        7. NO BUG CASE:
           - If analyzed code correctly follows the patterns and logic in the documentation, return "line_numbers": [].
        
        OUTPUT FORMAT:
        Return ONLY a JSON object with this format:
        {{
            "line_numbers": [<int>, <int>], // List of 1-based line numbers
            "confidence": <float between 0.0 and 1.0>,
            "reasoning": "<brief internal reasoning>"
        }}
        """
        
        prompt = ChatPromptTemplate.from_template(prompt_text)
        
        if self.llm:
            chain = prompt | self.llm | StrOutputParser()
            try:
                response = chain.invoke({
                    "docs": docs_text,
                    "numbered_code": numbered_code
                })
                
                # Parse JSON response
                cleaned_response = response.strip()
                if cleaned_response.startswith("```json"):
                    cleaned_response = cleaned_response[7:-3]
                elif cleaned_response.startswith("```"):
                    cleaned_response = cleaned_response[3:-3]
                
                start_idx = cleaned_response.find('{')
                end_idx = cleaned_response.rfind('}') + 1
                if start_idx != -1 and end_idx != -1:
                    cleaned_response = cleaned_response[start_idx:end_idx]
                
                result = json.loads(cleaned_response)
                
                # Handle single or multiple lines
                lines = result.get('line_numbers', [])
                if isinstance(lines, int):
                    lines = [lines]
                elif isinstance(lines, list):
                    lines = [int(x) for x in lines]
                
                # Validate line numbers exist in code
                total_lines = len(numbered_code.split('\n'))
                valid_lines = [ln for ln in lines if 1 <= ln <= total_lines]
                
                if len(valid_lines) != len(lines):
                    self.logger.warning(f"Filtered invalid line numbers: {lines} -> {valid_lines} (Total lines: {total_lines})")
                
                state['detected_lines'] = valid_lines
                state['confidence_score'] = float(result.get('confidence', 0.0))
                state['internal_reasoning'] = result.get('reasoning', '')
                state['mcp_docs_text'] = docs_text
                
                self.log_step(f"Detected bugs at lines {state['detected_lines']} with confidence {state['confidence_score']}")
                
            except Exception as e:
                self.logger.error(f"Error during bug detection LLM call: {e}")
                state['detected_lines'] = []
                state['confidence_score'] = 0.0
        else:
            self.logger.error("LLM not initialized")
            
        return state
