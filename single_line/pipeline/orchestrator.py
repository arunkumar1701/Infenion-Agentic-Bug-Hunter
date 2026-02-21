"""
Pipeline Orchestrator - Main execution controller.
"""

import logging
from typing import Dict, Any

from agents import (
    InputProcessor,
    BugDetector,
    BugExplainer,
    OutputGenerator
)


class Orchestrator:
    """
    Main orchestrator that connects all agents in sequence.
    
    Manages the end-to-end pipeline execution.
    """
    
    def __init__(self, api_key: str = None, logger: logging.Logger = None):
        """
        Initialize the orchestrator with agents.
        
        Args:
            api_key: Gemini API key for explanation generation
            logger: Logger instance
        """
        self.logger = logger or logging.getLogger("Orchestrator")
        
        # Initialize agents
        self.input_processor = InputProcessor(logger=self.logger)
        self.bug_detector = BugDetector(logger=self.logger)
        self.bug_explainer = BugExplainer(api_key=api_key, logger=self.logger)
        self.output_generator = OutputGenerator(logger=self.logger)
        
        self.logger.info("Orchestrator initialized with all agents")
    
    def run_pipeline(self, input_csv: str, output_csv: str) -> Dict[str, Any]:
        """
        Execute the complete bug detection pipeline.
        
        Args:
            input_csv: Path to input CSV file
            output_csv: Path to output CSV file
            
        Returns:
            Dictionary containing execution results
        """
        self.logger.info("="*60)
        self.logger.info("Starting Agentic Bug Hunter Pipeline")
        self.logger.info("="*60)
        
        try:
            # Stage 1: Input Processing
            self.logger.info("\n[Stage 1/4] Input Processing")
            data = self.input_processor.process({'csv_path': input_csv})
            self.logger.info(f"✓ Loaded {len(data['samples'])} samples")
            
            # Stage 2: Bug Detection
            self.logger.info("\n[Stage 2/4] Bug Detection (Deterministic Diff)")
            data = self.bug_detector.process(data)
            self.logger.info("✓ Bug detection completed")
            
            # Stage 3: Explanation Generation
            self.logger.info("\n[Stage 3/4] Explanation Generation")
            data = self.bug_explainer.process(data)
            self.logger.info("✓ Explanations generated")
            
            # Stage 4: Output Generation
            self.logger.info("\n[Stage 4/4] Output Generation")
            data['output_path'] = output_csv
            result = self.output_generator.process(data)
            self.logger.info(f"✓ Output written to {output_csv}")
            
            # Summary
            self.logger.info("\n" + "="*60)
            self.logger.info("Pipeline Execution Completed Successfully!")
            self.logger.info(f"Processed {result['sample_count']} code samples")
            self.logger.info(f"Output file: {result['output_path']}")
            self.logger.info("="*60)
            
            return {
                'status': 'success',
                'sample_count': result['sample_count'],
                'output_file': result['output_path']
            }
        
        except Exception as e:
            self.logger.error(f"\n{'='*60}")
            self.logger.error(f"Pipeline Execution Failed!")
            self.logger.error(f"Error: {str(e)}")
            self.logger.error("="*60)
            raise
