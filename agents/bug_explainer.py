from typing import Dict, Any
from .base_agent import BaseAgent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

class BugExplainerAgent(BaseAgent):
    """
    Generates a user-friendly explanation for the detected bug.
    """
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        detected_lines = state.get('detected_lines', [])
        
        if not detected_lines:
            state['bug_explanation'] = ""
            return state
            
        self.log_step("Generating explanation")
        
        code = state.get('code', '')
        docs_text = state.get('mcp_docs_text', '')
        reasoning = state.get('internal_reasoning', '')
        numbered_code = state.get('line_numbered_code', '')
        
        # Get content for all buggy lines
        lines = code.split('\n')
        buggy_content = []
        for ln in detected_lines:
            if 0 < ln <= len(lines):
                buggy_content.append(f"Line {ln}: {lines[ln-1].strip()}")
        
        buggy_context = "\n".join(buggy_content)
        
        prompt_text = """
        You are a technical expert providing very crisp, concise bug explanations.
        
        BUG DETAILS:
        - Buggy Lines: {detected_lines}
        - Code Context: 
        {buggy_context}
        - Internal Analysis: {reasoning}
        
        RELEVANT DOCUMENTATION:
        {docs_text}
        
        TASK:
        Generate a precise, beginner-friendly overall explanation.
        Focus on the Root Cause or the Shared Pattern in the analysis.
        Do NOT mention specific line numbers in the explanation text.
        The user will see the line numbers in a separate column.
        
        STYLE EXAMPLES:
        - "The code correctly uses TA::MULTI_PORT but incorrectly uses .burst() instead of .execute() for final delivery."
        - "Structure Error: The RDI_END and RDI_BEGIN blocks are inverted; ensure BEGIN comes before END."
        - "Incorrect Mode: Setting VECD mode breaks subsequent copyLabel commands which require VTT."
        
        REQUIREMENTS:
        1. Be direct, clear, and beginner-friendly.
        2. Explain the error directly without indexing lines.
        3. Do NOT mention "documentation", "provided patterns", or "server results".
        4. No fillers like "I think" or "Based on my analysis".
        5. No markdown.
        6. CRITICAL: DO NOT USE COMMAS (use semicolons or dashes instead).
        
        OUTPUT:
        The explanation string only (no quotes).
        """
        
        prompt = ChatPromptTemplate.from_template(prompt_text)
        
        if self.llm:
            chain = prompt | self.llm | StrOutputParser()
            try:
                explanation = chain.invoke({
                    "detected_lines": str(detected_lines),
                    "buggy_context": buggy_context,
                    "reasoning": reasoning,
                    "docs_text": docs_text
                })
                
                state['bug_explanation'] = explanation.strip()
                self.log_step("Explanation generated")
                
            except Exception as e:
                self.logger.error(f"Error generating explanation: {e}")
                state['bug_explanation'] = "Error generating explanation."
        else:
            state['bug_explanation'] = f"Issue detected at lines {detected_lines}."
            
        return state
