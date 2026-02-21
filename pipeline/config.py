import os
from dotenv import load_dotenv

load_dotenv()

class PipelineConfig:
    """
    Configuration for the pipeline execution
    """
    
    # Pipeline Settings
    MAX_RETRIES = 1
    
    # LLM Settings
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")
    TEMPERATURE = 0  # Deterministic output
    
    # MCP Settings
    EMBEDDING_MODEL_PATH = r".\server\embedding_model"
    STORAGE_PATH = r".\server\storage"
    
    # Output Settings
    DEFAULT_OUTPUT_FILE = "output.csv"
