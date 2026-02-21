"""
LLM Factory
Creates configured LLM instances for agents
"""

import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from .logger import logger

# Load environment variables
load_dotenv()

def create_llm(temperature=0):
    """
    Create an LLM instance based on configuration
    """
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    
    try:
        if provider == "gemini":
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                logger.warning("GOOGLE_API_KEY not found in environment")
                
            return ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                temperature=temperature,
                google_api_key=api_key,
                convert_system_message_to_human=True
            )
            
        elif provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                logger.warning("OPENAI_API_KEY not found in environment")
                
            return ChatOpenAI(
                model="gpt-4o-mini",
                temperature=temperature,
                openai_api_key=api_key
            )
            
        elif provider == "mock":
            logger.info("Using Mock LLM for testing")
            return MockLLM()
            
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
            
    except Exception as e:
        logger.error(f"Failed to create LLM: {e}")
        raise

class MockLLM:
    """
    A simple mock LLM that returns deterministic JSON responses for testing.
    Compatible with LangChain's invoke interface.
    """
    def invoke(self, input_data):
        # Mock response for bug detection (Identify ALL lines)
        if "Identify ALL lines" in str(input_data):
            return """
            ```json
            {
                "line_numbers": [3],
                "confidence": 0.95,
                "reasoning": "Mock reasoning: Range overflow detected based on context."
            }
            ```
            """
        # Mock response for explanation (crisp but descriptive)
        elif "Generate a clear, concise explanation" in str(input_data):
            return "Value 31V exceeds limit of 30V causing a potential overflow violation."
            
        return "Mock response"

