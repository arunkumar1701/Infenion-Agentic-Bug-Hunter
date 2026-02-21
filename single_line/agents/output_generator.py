"""
Output Generation Agent - Exports results to CSV.
"""

import csv
from typing import Dict, List, Any
from .base_agent import BaseAgent


class OutputGenerator(BaseAgent):
    """
    Agent responsible for generating submission-ready CSV output.
    
    Formats and validates results according to Infineon requirements.
    """
    
    def __init__(self, logger=None):
        super().__init__("OutputGenerator", logger)
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate output CSV file from processed samples.
        
        Args:
            data: Dictionary containing 'samples' list and 'output_path'
            
        Returns:
            Dictionary with 'output_path' and validation results
        """
        samples = data.get('samples', [])
        output_path = data.get('output_path', 'output.csv')
        
        self.log_info(f"Generating output CSV: {output_path}")
        
        # Validate samples before writing
        self.validate_samples(samples)
        
        # Write to CSV
        self.write_csv(samples, output_path)
        
        self.log_info(f"Successfully wrote {len(samples)} results to {output_path}")
        
        return {
            'output_path': output_path,
            'sample_count': len(samples)
        }
    
    def validate_samples(self, samples: List[Dict[str, Any]]):
        """
        Validate samples before writing to CSV.
        
        Args:
            samples: List of processed samples
            
        Raises:
            ValueError: If validation fails
        """
        if not samples:
            raise ValueError("No samples to write to output")
        
        for sample in samples:
            # Check required fields
            if 'ID' not in sample:
                raise ValueError(f"Sample missing ID field")
            
            if 'bug_line' not in sample:
                raise ValueError(f"Sample {sample['ID']} missing bug_line field")
            
            if 'generated_explanation' not in sample:
                raise ValueError(f"Sample {sample['ID']} missing generated_explanation field")
            
            bug_lines = sample.get('bug_lines')
            if bug_lines is not None:
                if not isinstance(bug_lines, list) or not bug_lines:
                    raise ValueError(f"Sample {sample['ID']} has invalid bug_lines: {bug_lines}")
                if not all(isinstance(n, int) and n >= 1 for n in bug_lines):
                    raise ValueError(f"Sample {sample['ID']} has invalid bug_lines: {bug_lines}")
            else:
                bug_line = sample['bug_line']
                if not isinstance(bug_line, int) or bug_line < 1:
                    raise ValueError(f"Sample {sample['ID']} has invalid bug_line: {bug_line}")
            
            # Validate explanation is non-empty
            explanation = sample['generated_explanation']
            if not explanation or not explanation.strip():
                raise ValueError(f"Sample {sample['ID']} has empty explanation")
        
        self.log_debug("All samples validated successfully")

    def _format_detected_bug_line(self, sample: Dict[str, Any]) -> str:
        bug_lines = sample.get('bug_lines')
        if isinstance(bug_lines, list) and bug_lines:
            unique_sorted = sorted(set(bug_lines))
            return ",".join(str(n) for n in unique_sorted)
        return str(sample['bug_line'])
    
    def write_csv(self, samples: List[Dict[str, Any]], output_path: str):
        """
        Write samples to CSV file.
        
        Args:
            samples: List of processed samples
            output_path: Path to output CSV file
        """
        # Strict Header format required by Infineon
        fieldnames = ['Code ID', 'Detected Bug Line', 'Generated Explanation']
        
        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                # Write header
                writer.writeheader()
                
                # Write rows
                for sample in samples:
                    # Sanity check explanation for commas (DictWriter handles quotes automatically, but good to check)
                    explanation = sample['generated_explanation'].strip()
                    if not explanation:
                        explanation = "Error: Detailed explanation could not be generated."
                    
                    writer.writerow({
                        'Code ID': sample['ID'],
                        'Detected Bug Line': self._format_detected_bug_line(sample),
                        'Generated Explanation': explanation
                    })
        
        except Exception as e:
            self.log_error(f"Failed to write CSV: {e}")
            raise
