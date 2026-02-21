#!/usr/bin/env python3
"""
Agentic Bug Hunter - Main Entry Point

Usage:
    python main.py --input samples.csv --output output.csv
    python main.py --input samples.csv --output output.csv --api-key YOUR_API_KEY
"""

import argparse
import sys
from pathlib import Path

from pipeline import Orchestrator, Config
from utils import setup_logger


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Agentic Bug Hunter - Automated Bug Detection System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --input samples.csv --output output.csv
  python main.py --input samples.csv --output output.csv --api-key YOUR_GEMINI_KEY
  python main.py --input samples.csv --output output.csv --log-level DEBUG
        """
    )
    
    parser.add_argument(
        '--input',
        type=str,
        default='samples.csv',
        help='Input CSV file path (default: samples.csv)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='output.csv',
        help='Output CSV file path (default: output.csv)'
    )
    
    parser.add_argument(
        '--api-key',
        type=str,
        default=None,
        help='Gemini API key for explanation generation (optional)'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        help='Logging level (default: INFO)'
    )
    
    parser.add_argument(
        '--log-file',
        type=str,
        default=None,
        help='Log file path (optional, logs to console by default)'
    )
    
    return parser.parse_args()


def validate_input_file(input_path: str) -> bool:
    """
    Validate that input file exists.
    
    Args:
        input_path: Path to input CSV file
        
    Returns:
        True if file exists, False otherwise
    """
    if not Path(input_path).exists():
        print(f"❌ Error: Input file not found: {input_path}")
        return False
    return True


def main():
    """Main execution function."""
    # Parse arguments
    args = parse_arguments()
    
    # Setup logger
    logger = setup_logger(
        name="BugHunter",
        level=args.log_level,
        log_file=args.log_file
    )
    
    # Validate input
    if not validate_input_file(args.input):
        sys.exit(1)
    
    # Configure API key if provided
    api_key = args.api_key or Config.GEMINI_API_KEY
    if api_key:
        Config.set_api_key(api_key)
        logger.info("Gemini API key configured")
    else:
        logger.info("No Gemini API key provided - using rule-based explanations")
    
    # Initialize orchestrator
    try:
        orchestrator = Orchestrator(api_key=api_key, logger=logger)
    except Exception as e:
        logger.error(f"Failed to initialize orchestrator: {e}")
        sys.exit(1)
    
    # Run pipeline
    try:
        result = orchestrator.run_pipeline(
            input_csv=args.input,
            output_csv=args.output
        )
        
        # Exit successfully
        logger.info("\n✅ Execution completed successfully!")
        sys.exit(0)
    
    except Exception as e:
        logger.error(f"\n❌ Execution failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
