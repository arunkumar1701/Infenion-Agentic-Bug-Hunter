"""
Input Processing Agent - Parses CSV and normalizes code.
"""

import csv
import re
from typing import Dict, List, Any
from .base_agent import BaseAgent


class InputProcessor(BaseAgent):
    """
    Agent responsible for loading and preprocessing input data.
    
    Reads CSV dataset, normalizes code formatting, and adds line numbers.
    """
    
    def __init__(self, logger=None):
        super().__init__("InputProcessor", logger)
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Load and process the input CSV dataset.
        
        Args:
            data: Dictionary containing 'csv_path' key
            
        Returns:
            Dictionary with 'samples' list containing processed code samples
        """
        csv_path = data.get('csv_path')
        if not csv_path:
            raise ValueError("csv_path not provided in input data")
        
        self.log_info(f"Loading dataset from: {csv_path}")
        samples = self.read_dataset(csv_path)
        
        self.log_info(f"Loaded {len(samples)} code samples")
        
        # Process each sample
        for sample in samples:
            sample['buggy_code_lines'] = self.add_line_numbers(sample['Code'])
            sample['correct_code_lines'] = self.add_line_numbers(sample['Correct Code'])
        
        return {'samples': samples}
    
    def read_dataset(self, csv_path: str) -> List[Dict[str, str]]:
        """
        Read CSV dataset and return list of samples.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            List of dictionaries, each representing a code sample
        """
        samples = []
        
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    samples.append({
                        'ID': row['ID'],
                        'Code': row['Code'],
                        'Correct Code': row['Correct Code'],
                        'Context': row['Context'],
                        'Explanation': row['Explanation']
                    })
        except Exception as e:
            self.log_error(f"Failed to read CSV: {e}")
            raise
        
        return samples
    
    def add_line_numbers(self, code: str) -> List[Dict[str, Any]]:
        """
        Add explicit line numbers to code.
        
        STRICT: Strip leading/trailing blank lines from the whole block before numbering.
        
        Args:
            code: Source code string
            
        Returns:
            List of dictionaries with 'line_num' and 'content' keys
        """
        # Strict handling: Remove potential CSV artifact newlines at start/end
        code = code.strip()
        
        lines = code.split('\n')
        numbered_lines = []
        
        for i, line in enumerate(lines, 1):
            numbered_lines.append({
                'line_num': i,
                'content': line,
                'normalized': self.normalize_code_line(line)
            })
        
        return numbered_lines
    
    def normalize_code_line(self, line: str) -> str:
        """
        Normalize a code line for comparison.
        
        Removes leading/trailing whitespace and comments.
        
        Args:
            line: Source code line
            
        Returns:
            Normalized line
        """
        # Remove leading/trailing whitespace
        normalized = line.strip()
        
        # Remove single-line comments (C++ style //)
        if '//' in normalized:
            normalized = normalized.split('//')[0].strip()
        
        return normalized
