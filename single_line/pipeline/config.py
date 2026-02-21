"""
Configuration for the bug hunter pipeline.
"""

import os


class Config:
    """
    Configuration parameters for the bug hunter system.
    """
    
    # Gemini API Key
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    
    # MCP Server settings
    MCP_SERVER_HOST = os.getenv('MCP_SERVER_HOST', 'localhost')
    MCP_SERVER_PORT = int(os.getenv('MCP_SERVER_PORT', '8003'))
    
    # Determinism controls
    RANDOM_SEED = 42
    
    # Logging settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # File paths (can be overridden)
    DEFAULT_INPUT = 'samples.csv'
    DEFAULT_OUTPUT = 'output.csv'
    
    @classmethod
    def set_api_key(cls, api_key: str):
        """Set the Gemini API key."""
        cls.GEMINI_API_KEY = api_key
    
    @classmethod
    def get_config_dict(cls) -> dict:
        """Get configuration as dictionary."""
        return {
            'gemini_api_key': cls.GEMINI_API_KEY,
            'mcp_host': cls.MCP_SERVER_HOST,
            'mcp_port': cls.MCP_SERVER_PORT,
            'log_level': cls.LOG_LEVEL
        }
