# Agentic Bug Hunter System - Implementation Plan
**Infineon Hackathon Solution**

Build a modular, agent-based pipeline to automatically analyze C++ source code with documentation, identify critical bugs at line-level precision, and export results in CSV format.

## User Review Required

> [!IMPORTANT]
> **Infineon Evaluation Criteria**: This solution will be evaluated on:
> - **40%**: Accuracy of Bug Detection (line-level precision)
> - **30%**: Bug Explanations (quality and reference to documentation)
> - **30%**: Agents and MCP Utilization (proper use of MCP server)

> [!IMPORTANT]
> **Server Folder Preservation**: The existing `server/` directory (containing the MCP server with RAG capabilities for documentation lookup) will NOT be modified as requested.

> [!NOTE]
> **Input Dataset**: The system processes `samples.csv` with columns: ID, Code, Correct Code, Context, Explanation
> - **Code**: Buggy C++ snippet (RDI API usage) - PRIMARY INPUT
> - **Correct Code**: Reference correct version - USED FOR BUG DETECTION (compare to find differences)
> - **Context**: Documentation/usage information - USED FOR EXPLANATIONS
> - **Explanation**: Ground truth bug description - USED ONLY FOR VALIDATION (never copied to output)

> [!WARNING]
> **Critical Strategy**: The "Correct Code" column is the KEY to deterministic bug detection. We compare buggy vs correct code line-by-line to identify the exact divergence point. This ensures 100% reproducibility and eliminates hallucination.

### Field Usage Strategy

| Column | Usage in Pipeline |
|--------|------------------|
| **ID** | Unique identifier for each code snippet |
| **Code** | Buggy source code (PRIMARY INPUT for detection) |
| **Correct Code** | Reference-only for diff-based bug detection |
| **Context** | Documentation / expected behavior for explanations |
| **Explanation** | Ground truth (used ONLY for accuracy validation, NEVER copied) |

> [!CAUTION]
> **Correct Code and Explanation are NOT part of output**  
> They are used internally for detection accuracy and validation only.

> [!NOTE]
> **Output Format** (per Infineon requirements):
> - File: `output.csv`
> - Columns: `Code ID | Detected Bug Line | Generated Explanation`
> - Must pinpoint exact line number containing the bug
> - Explanations must reference documentation where applicable

## Proposed Changes

### Core Architecture

The system follows a **single-responsibility agent pattern** where each agent performs one well-defined task:

```mermaid
graph TD
    A[samples.csv Dataset] --> B[Input Processing Agent]
    B --> C[Bug Detection Agent\nDeterministic Diff]
    C --> D[Bug Explanation Agent\nMCP Enhanced]
    D --> E[Output Generation Agent]
    E --> F[output.csv Output]
    
    style B fill:#e1f5ff
    style C fill:#ffe1e1
    style D fill:#fff4e1
    style E fill:#e1ffe1
```

**Key Improvements from Reference Plan**:
- ✅ Removed Bug Validator (validation integrated into detector)
- ✅ Deterministic diff-based bug detection (buggy vs correct code)
- ✅ MCP server used for explanation enrichment (not primary detection)
- ✅ Simplified 4-agent pipeline for clarity

---

### Component 1: Agent Framework

#### [NEW] agents/base_agent.py
- Abstract base class defining the agent interface
- Ensures single-responsibility and deterministic output
- Provides logging and error handling infrastructure

#### [NEW] agents/input_processor.py
- **Responsibility**: Parse CSV input and normalize code
- **Input**: Raw CSV file path
- **Output**: Structured data with line-numbered code
- **Key Functions**:
  - `read_dataset(csv_path)`: Load and validate CSV
  - `normalize_code(code_str)`: Clean and format code
  - `add_line_numbers(code_str)`: Assign explicit line numbers
  - `create_context(code, documentation)`: Combine code + docs

#### [NEW] agents/bug_detector.py
- **Responsibility**: Identify the single most critical buggy line
- **Input**: Line-numbered buggy code + correct code + context
- **Output**: Single line number (deterministic)
- **Strategy** (Deterministic Diff-Based Approach): 
  - Compare buggy code with correct code line-by-line
  - Detect the **first line where behavior diverges**
  - Apply normalization (whitespace, comments) before comparison
  - Select exactly **one line number** (the first significant difference)
  - Fallback: Use MCP server documentation retrieval if correct code unavailable
- **Design Constraints**:
  - Always return a single integer
  - Deterministic behavior (same input → same output)
  - Zero hallucination (based on actual code comparison)

#### [REMOVED] ~~agents/bug_validator.py~~ (merged into bug_detector)
- Validation logic integrated directly into bug detector
- Deterministic comparison eliminates need for separate validation
- Reduces pipeline complexity while maintaining accuracy

#### [NEW] agents/bug_explainer.py
- **Responsibility**: Generate human-readable explanations
- **Input**: Bug line number + buggy code line + correct code line + context + MCP docs
- **Output**: 1-2 concise sentences
- **Explanation Rules**:
  - Explain *what* is wrong and *why*
  - Reference documented expected behavior (from context/MCP)
  - Do NOT copy dataset explanation verbatim
  - Simple, clear language (technical + non-technical audience)
- **Example**: "The method name used on line 5 is incorrect. According to the documented API usage, `readHumSensor()` should be invoked instead of `readHumanSeniority()`."
- **MCP Integration**: Query MCP server for relevant API documentation to enrich explanations

#### [NEW] agents/output_generator.py
- **Responsibility**: Format and export results
- **Input**: Aggregated results from all samples
- **Output**: CSV file (`output.csv`) with exact schema
- **Schema**: `Code ID,Detected Bug Line,Generated Explanation`
- **Validation Checks**:
  - Row count equals input count
  - Every row has a valid integer line number (> 0)
  - No empty explanations
  - Column names and order strictly enforced

---

### Component 2: Pipeline Orchestration

#### [NEW] pipeline/orchestrator.py
- Main execution controller
- Connects all agents in sequence
- Manages data flow between agents
- Provides progress tracking and logging
- **Key Method**: `run_pipeline(input_csv, output_csv)` - Full end-to-end execution

#### [NEW] pipeline/config.py
- Configuration parameters for agents
- Path settings
- Determinism controls (random seeds, temperature=0 for any LLM calls)

---

### Component 3: Utilities

#### [NEW] utils/logger.py
- Centralized logging configuration
- Progress tracking helpers

#### [NEW] utils/mcp_client.py
- Client wrapper for the existing MCP server
- Provides easy access to `search_documents()` functionality
- Handles connection and error management

---

### Component 4: Main Entry Point

#### [NEW] main.py
- Command-line interface
- Usage: `python main.py --input samples.csv --output output.csv`
- No interaction required - fully automated
- Returns exit code 0 on success
- Logs progress and MCP server interactions

#### [NEW] requirements-bug-hunter.txt
- Additional dependencies for the bug hunter system
- Separate from server requirements to avoid conflicts
- Will be renamed to `requirements.txt` for final submission

#### [NEW] package_submission.py
- Utility script to package submission as `TeamName_Submission.zip`
- Automatically organizes files according to Infineon structure
- Validates presence of required files (output.csv, code/, requirements.txt)

---

### Component 5: Documentation

#### [NEW] README_BUG_HUNTER.md
- System overview and architecture
- Installation instructions
- Usage examples
- Design principles

---

## Design Principles Implementation

### 1. Single-Responsibility Agents
Each agent class has exactly one public method that defines its core functionality. Internal helper methods support this single responsibility.

### 2. Deterministic Output
- All agents use fixed random seeds where applicable
- Bug detection follows a deterministic diff-based algorithm
- Results are 100% reproducible across runs with the same input
- Zero hallucination (based on actual code comparison)

### 3. Explainability First
- Every bug detection includes a detailed explanation
- Explanations follow a standard template (What → Why)
- Language is accessible to both technical and non-technical users
- Documentation references from MCP server

### 4. Environment Agnostic
- No hardcoded absolute paths
- Configuration via environment variables or config file
- Works on any OS with Python 3.8+

---

---

## Submission Requirements

**Per Infineon Guidelines**, the final deliverable must be:

**Folder Structure**: `TeamName_Submission.zip` containing:
```
TeamName_Submission/
├── output.csv              # Bug detection results
├── code/                   # All solution scripts
│   ├── agents/
│   │   ├── base_agent.py
│   │   ├── input_processor.py
│   │   ├── bug_detector.py
│   │   ├── bug_explainer.py
│   │   └── output_generator.py
│   ├── pipeline/
│   │   ├── orchestrator.py
│   │   └── config.py
│   ├── utils/
│   │   ├── logger.py
│   │   └── mcp_client.py
│   └── main.py
├── requirements.txt        # Python dependencies
└── README.md              # Usage instructions
```

**Note**: No model files required (using MCP server for documentation retrieval)

---

## Verification Plan

### Automated Tests

#### Unit Tests
```bash
# Install test dependencies
pip install pytest pytest-cov

# Run unit tests
pytest tests/unit/ -v --cov=agents --cov=pipeline
```

**Test Coverage**:
- `tests/unit/test_input_processor.py`: Test CSV parsing, code normalization, line numbering
- `tests/unit/test_bug_detector.py`: Test deterministic diff-based detection
- `tests/unit/test_bug_explainer.py`: Test explanation generation quality
- `tests/unit/test_output_generator.py`: Test CSV format compliance

#### Integration Test
```bash
# Run full pipeline integration test
pytest tests/integration/test_pipeline.py -v
```

**Test Case**: Process a subset of `samples.csv` (5-10 samples) and verify:
- All samples produce exactly one bug line number
- Explanations are non-empty and meet length requirements
- Output CSV has correct schema and format

---

### Manual Verification

#### Step 1: Start MCP Server (Optional - for explanation enrichment)
```bash
cd "c:\Users\Arun Kumar\sem 6\infenon"
python server/mcp_server.py
```
**Expected**: Server starts on port 8003, loads embedding model and vector index

#### Step 2: Install Dependencies
```bash
# In a new terminal
cd "c:\Users\Arun Kumar\sem 6\infenon"
pip install -r requirements-bug-hunter.txt
```

#### Step 3: Run Pipeline
```bash
python main.py --input samples.csv --output output.csv
```

**Expected Output**:
- Console: Progress indicators showing:
  - Input processing (X samples loaded)
  - Bug detection (deterministic diff comparison)
  - Explanation generation (MCP enhanced)
  - CSV export completed
- File: `output.csv` created with 3 columns (Code ID, Detected Bug Line, Generated Explanation)
- Exit code: 0

#### Step 4: Validate Results
Manually inspect `output.csv`:
- Row count matches input samples count (11 samples in provided CSV)
- Each row has a valid integer line number
- Explanations are clear and concise (1-2 sentences)
- Explanations reference documentation where applicable

Compare 2-3 entries against the known bugs in `samples.csv` to validate accuracy.

---

### Accuracy Benchmarking

**Evaluation Against Infineon Criteria**:

Since `samples.csv` includes ground truth (Explanation column often mentions the buggy line), we can validate:

#### 1. Bug Detection Accuracy (40% of score)
```bash
# Run accuracy evaluation
python evaluate_accuracy.py --predictions output.csv --ground_truth samples.csv
```

**Metrics**:
- Exact line match percentage (target: >90%)
- Off-by-one tolerance percentage (line ±1)
- Completely missed bugs

#### 2. Explanation Quality (30% of score)
**Manual Review Checklist**:
- [ ] Explanation references documentation (MCP server usage)
- [ ] Clear description of what's wrong
- [ ] Concise format (1-2 sentences)
- [ ] Does NOT copy dataset explanation verbatim

#### 3. MCP Utilization (30% of score)
**Validation**:
- [ ] MCP server queried for explanation enrichment
- [ ] Retrieved documentation used in explanations
- [ ] Logs show MCP search_documents() calls

**Agent Design Score**:
- [ ] Clear single-responsibility agents (4-agent pipeline)
- [ ] Deterministic diff-based detection approach
- [ ] Proper error handling and logging
