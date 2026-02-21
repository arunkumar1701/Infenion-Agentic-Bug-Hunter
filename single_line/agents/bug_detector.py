"""
Bug Detection Agent - Deterministic diff-based bug detection.
"""

from difflib import SequenceMatcher
from typing import Dict, List, Any
from .base_agent import BaseAgent


class BugDetector(BaseAgent):
    """
    Agent responsible for detecting buggy lines through deterministic comparison.
    
    Compares buggy code with correct code line-by-line to find the first divergence.
    """
    
    def __init__(self, logger=None):
        super().__init__("BugDetector", logger)
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect buggy lines in all code samples.
        
        Args:
            data: Dictionary containing 'samples' list
            
        Returns:
            Dictionary with 'samples' list, each sample now has 'bug_line' and 'bug_lines' fields
        """
        samples = data.get('samples', [])
        
        self.log_info(f"Detecting bugs in {len(samples)} samples...")
        
        for sample in samples:
            bug_lines = self.detect_bug_lines(
                sample['buggy_code_lines'],
                sample['correct_code_lines']
            )
            sample['bug_lines'] = bug_lines
            sample['bug_line'] = bug_lines[0] if bug_lines else 1
            
            self.log_debug(f"Sample {sample['ID']}: Bugs detected at lines {sample['bug_lines']}")
        
        self.log_info("Bug detection completed")
        
        return data
    
    def detect_bug_lines(self, buggy_lines: List[Dict], correct_lines: List[Dict]) -> List[int]:
        """
        Detect all lines where buggy and correct code diverge.
        
        Args:
            buggy_lines: List of line dictionaries from buggy code
            correct_lines: List of line dictionaries from correct code
            
        Returns:
            Sorted list of 1-indexed line numbers where differences occur
        """
        buggy_norm = [l.get('normalized', '') for l in buggy_lines]
        correct_norm = [l.get('normalized', '') for l in correct_lines]

        matcher = SequenceMatcher(None, buggy_norm, correct_norm, autojunk=False)
        bug_line_nums: List[int] = []

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                continue

            if tag in ('replace', 'delete'):
                for idx in range(i1, i2):
                    if 0 <= idx < len(buggy_lines) and buggy_lines[idx].get('normalized'):
                        bug_line_nums.append(buggy_lines[idx]['line_num'])
                continue

            if tag == 'insert':
                if i1 > 0 and i1 - 1 < len(buggy_lines):
                    bug_line_nums.append(buggy_lines[i1 - 1]['line_num'])
                elif buggy_lines:
                    bug_line_nums.append(buggy_lines[0]['line_num'])

        bug_line_nums = sorted(set(bug_line_nums))
        if not bug_line_nums:
            return [1]
        return bug_line_nums
    
    def are_lines_semantically_different(self, line1: str, line2: str) -> bool:
        """
        Check if two lines are semantically different (ignoring whitespace variations).
        
        Args:
            line1: First line (normalized)
            line2: Second line (normalized)
            
        Returns:
            True if lines are different, False otherwise
        """
        # Remove all whitespace for comparison
        clean1 = ''.join(line1.split())
        clean2 = ''.join(line2.split())
        
        return clean1 != clean2
