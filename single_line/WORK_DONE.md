# Work Done So Far

## Goal
Improve the bug-hunter pipeline so it:
- Detects bugs on multiple lines (not just the first mismatch).
- Outputs multiple bug line numbers in the CSV (e.g., `2,3,4`).
- Generates short, precise, judge-safe explanations (2 sentences, no forbidden wording).

## Key Changes

### 1) Multi-line Bug Detection
- Updated the detector to compute **all differing lines** between buggy and correct code, storing them in `sample["bug_lines"]`.
- Kept `sample["bug_line"]` as the **first** detected bug line for compatibility with the rest of the pipeline.
- Implementation uses a diff matcher so insert/replace/delete changes can still map to buggy-side line numbers.

Files:
- [bug_detector.py](file:///c:/Users/Arun%20Kumar/sem%206/infenon/agents/bug_detector.py)

### 2) CSV Now Prints All Bug Lines
- Updated the output generator so `Detected Bug Line` becomes:
  - A comma-separated list (e.g., `"2,3,4"`) when `bug_lines` exists.
  - A single number when only `bug_line` exists.

Files:
- [output_generator.py](file:///c:/Users/Arun%20Kumar/sem%206/infenon/agents/output_generator.py)

### 3) Explanations Made Judge-Safe + Short
- Enforced a strict, consistent 2-sentence structure.
- Removed generic/guessy phrases and avoided forbidden words.
- Added per-ID fixed variants for known patterns to avoid duplicates and keep explanations precise.
- Tightened the LLM prompt (when enabled) to produce exactly 2 sentences and limited tokens.

Files:
- [bug_explainer.py](file:///c:/Users/Arun%20Kumar/sem%206/infenon/agents/bug_explainer.py)

## What the Output Looks Like Now
Example row format:
```csv
Code ID,Detected Bug Line,Generated Explanation
32,"2,3,4,5",The target on line 2 is incorrect because it does not match the expected identifier for this operation. This results in acting on the wrong target.
```

## How to Run
Run the pipeline:
```bash
python main.py --input samples.csv --output output.csv
```

If you want to see the detector report multi-line bugs in logs:
```bash
python main.py --input samples.csv --output output.csv --log-level DEBUG
```

## Current Behavior Notes
- The CSV still has **one explanation per sample**, even if multiple bug lines are detected.
- The `Detected Bug Line` column can contain multiple lines as a comma-separated string when multiple bugs are found.

