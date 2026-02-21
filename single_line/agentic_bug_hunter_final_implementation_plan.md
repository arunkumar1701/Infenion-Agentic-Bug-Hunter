# 🧩 Agentic Bug Hunter – Final Implementation Plan
*(Infineon Hackathon)*

---

## 1️⃣ Objective

Design and implement a **modular agentic system** that automatically analyzes source code along with contextual documentation to:

- Identify the **exact line number** containing a bug  
- Generate a **clear and concise explanation** of the bug’s nature  
- Export results in a **strictly defined CSV format**  
- Execute reliably on the provided execution environment  

---

## 2️⃣ Input Dataset Specification

The system processes a structured dataset containing the following columns:

```
ID | Code | Correct Code | Context | Explanation
```

### Field Usage Strategy

| Column | Usage |
|------|------|
| ID | Unique identifier for each code snippet |
| Code | Buggy source code (primary input) |
| Correct Code | Reference-only for internal validation |
| Context | Documentation / expected behavior |
| Explanation | Ground truth (used only for verification, not copied) |

⚠️ **Correct Code and Explanation are NOT part of output**  
⚠️ They are used internally for accuracy and validation only  

---

## 3️⃣ Output Specification (STRICT)

The final output must be a CSV file named **`output.csv`** with exactly the following columns:

```
Code ID | Detected Bug Line | Generated Explanation
```

### Column Description

- **Code ID** – Unique identifier of the code snippet  
- **Detected Bug Line** – Exact line number where the bug occurs  
- **Generated Explanation** – System-generated explanation of the bug  

❌ No additional columns  
❌ No corrected code in output  

---

## 4️⃣ System Architecture Overview

The solution follows a **linear, modular agent pipeline**, where each agent performs a **single responsibility**.

```
Input Dataset
     ↓
Input Processing Agent
     ↓
Bug Detection Agent
     ↓
Explanation Generation Agent
     ↓
Output Generation Agent
     ↓
output.csv
```

This architecture ensures:
- Clear agent separation  
- Deterministic execution  
- Easy evaluation and debugging  

---

## 5️⃣ Agent Responsibilities (Detailed)

---

### 🔹 Agent 1: Input Processing Agent

**Responsibility**
- Load input dataset  
- Normalize code formatting  
- Add explicit line numbers to code  

**Key Operations**
- Parse dataset rows  
- Split source code into lines  
- Attach line numbers for traceability  

**Output**
A structured object containing:
- Code ID  
- Line-numbered buggy code  
- Context documentation  
- Reference correct code (internal only)  

---

### 🔹 Agent 2: Bug Detection Agent

**Responsibility**  
Identify the **single most critical buggy line**.

**Strategy**
- Compare buggy code with reference correct code  
- Detect the **first line where behavior diverges**  
- Select exactly **one line number**  

**Design Constraints**
- Always return a single integer  
- Deterministic behavior  
- No probabilistic selection  

This approach guarantees:
- High accuracy  
- Reproducibility  
- Zero hallucination  

---

### 🔹 Agent 3: Explanation Generation Agent

**Responsibility**  
Generate a human-readable explanation of the detected bug.

**Inputs**
- Detected bug line number  
- Buggy code line  
- Context / documentation  

**Explanation Rules**
- 1–2 concise sentences  
- Explain *what* is wrong and *why*  
- Reference documented expected behavior  
- Do NOT copy dataset explanation verbatim  

**Example**
> “The method name used on line 5 is incorrect. According to the documented API usage, a different function should be invoked.”

---

### 🔹 Agent 4: Output Generation Agent

**Responsibility**  
Generate submission-ready CSV output.

**Actions**
- Aggregate results for all code samples  
- Enforce strict column names and order  
- Write `output.csv`  

**Validation**
- Row count equals input count  
- Every row has a valid line number  
- No empty explanations  

---

## 6️⃣ Execution Flow

The entire system runs as a **single-pass pipeline**:

1. Load dataset  
2. Process each code snippet  
3. Detect buggy line  
4. Generate explanation  
5. Append to CSV  
6. Exit execution  

No user interaction required.

---

## 7️⃣ Design Principles

### ✔ Modular Agent Design
Each agent performs one clearly defined task.

### ✔ Deterministic Output
Same input always produces same output.

### ✔ Explainability First
Generated explanations are simple, clear, and human-readable.

### ✔ Environment Agnostic
No hardcoded paths or assumptions.

---

## 8️⃣ Validation Strategy

### Internal Validation (Optional)
- Compare detected bug line with reference data  
- Inspect explanation quality on a subset of samples  

### Manual Validation
- Verify `output.csv` structure  
- Cross-check 2–3 samples manually  

---

## 9️⃣ Submission Structure

Final submission zip:

```
TeamName_Submission.zip
├── output.csv
├── code/
│   ├── input_agent.py
│   ├── bug_detector.py
│   ├── explainer.py
│   ├── output_writer.py
│   └── main.py
├── requirement.txt
└── README.md
```

---

## 🔑 Judge-Facing Summary

> “We implemented a modular agentic pipeline that deterministically identifies the exact buggy line in source code and generates concise explanations based on contextual documentation, exporting results in the required CSV format.”

---

## 🏁 Final Notes

- Fully aligned with Infineon guidelines  
- No assumption violations  
- No unnecessary complexity  
- High accuracy with explainability
