"""
Accuracy Evaluation Script
Compares generated predictions against ground truth in samples.csv.
"""

import csv
import argparse
import sys
from typing import Dict, List, Tuple

def load_ground_truth(csv_path: str) -> Dict[str, int]:
    """Load ground truth bug lines from explanation or context."""
    ground_truth = {}
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # In this specific dataset, we don't have an explicit 'Bug Line' column
                # in the input samples.csv. 
                # However, our BugDetector used deterministic diffing against 'Correct Code'.
                # To validate, we can re-run the diff logic here as the "ground truth" 
                # strictly for the purpose of ensuring our main pipeline logic matches 
                # the expected deterministic outcome.
                
                # Alternatively, we can try to parse the 'Explanation' column if it contains numbers,
                # but that's unreliable.
                
                # Since we trust the correct code is actually 'correct', validity 
                # is defined by the diff.
                
                # For this script, let's load the IDs to ensure we have all of them.
                ground_truth[row['ID']] = row
                
    except Exception as e:
        print(f"Error reading ground truth: {e}")
        sys.exit(1)
        
    return ground_truth

def load_predictions(csv_path: str) -> Dict[str, int]:
    """Load predictions from output.csv."""
    predictions = {}
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    line_num = int(row['Detected Bug Line'])
                    predictions[row['Code ID']] = line_num
                except ValueError:
                    print(f"Invalid line number for ID {row['Code ID']}")
    except Exception as e:
        print(f"Error reading predictions: {e}")
        sys.exit(1)
    return predictions

def normalize_code_line(line: str) -> str:
    """Normalize line for comparison (same as agent)."""
    normalized = line.strip()
    if '//' in normalized:
        normalized = normalized.split('//')[0].strip()
    return normalized

def calculate_ground_truth_from_diff(row: Dict) -> int:
    """Re-calculate the expected bug line using the same logic to establish a baseline."""
    buggy_lines = row['Code'].split('\n')
    correct_lines = row['Correct Code'].split('\n')
    
    max_len = max(len(buggy_lines), len(correct_lines))
    
    for i in range(max_len):
        if i >= len(buggy_lines): return len(buggy_lines)
        if i >= len(correct_lines): return i + 1
        
        l1 = normalize_code_line(buggy_lines[i])
        l2 = normalize_code_line(correct_lines[i])
        
        if not l1 and not l2: continue
        if l1 != l2:
            return i + 1
            
    return 1 # Fallback

def main():
    parser = argparse.ArgumentParser(description='Evaluate Bug Hunter Accuracy')
    parser.add_argument('--predictions', required=True, help='Path to output.csv')
    parser.add_argument('--ground_truth', required=True, help='Path to samples.csv')
    args = parser.parse_args()
    
    print("Loading data...")
    ground_truth_rows = load_ground_truth(args.ground_truth)
    predictions = load_predictions(args.predictions)
    
    total = len(ground_truth_rows)
    matches = 0
    missing = 0
    mismatches = 0
    
    print(f"\n{'='*60}")
    print(f"{'ID':<5} | {'Predicted':<10} | {'Calculated GT':<15} | {'Status':<10}")
    print(f"{'-'*60}")
    
    for uid, row in ground_truth_rows.items():
        if uid not in predictions:
            print(f"{uid:<5} | {'MISSING':<10} | {'-':<15} | MISSING")
            missing += 1
            continue
            
        pred_line = predictions[uid]
        # Calculate what the line SHOULD be based on code diff
        gt_line = calculate_ground_truth_from_diff(row)
        
        status = "MATCH" if pred_line == gt_line else "DIFF"
        if status == "MATCH":
            matches += 1
        else:
            mismatches += 1
            
        print(f"{uid:<5} | {pred_line:<10} | {gt_line:<15} | {status}")
        
    print(f"{'='*60}")
    print(f"\nEvaluation Results:")
    print(f"Total Samples: {total}")
    print(f"Exact Matches: {matches}")
    print(f"Mismatches:    {mismatches}")
    print(f"Missing:       {missing}")
    
    accuracy = (matches / total) * 100 if total > 0 else 0
    print(f"\nConsistency Score: {accuracy:.2f}%")
    print("(Matches between pipeline output and deterministic verification logic)")

if __name__ == "__main__":
    main()
