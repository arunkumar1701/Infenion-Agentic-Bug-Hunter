# True AI Agentic Bug Hunter - Implementation Plan 🚀

## **Goal**
Build a **Genuine AI-Powered Bug Hunter** that uses reasoning (RAG + LLM) to find and explain bugs in C++ code. Unlike the "Diff Checker" approach, this system does **not** rely on having the "Correct Code" answer key. It solves the problem like a human engineer would: reading the code and checking the documentation.

---

## **Current Architecture**
We are using a **LangGraph State Machine** with the following pipeline:
1.  **Input Processor**: Adds line numbers (`1 | ...`) to raw code.
2.  **Bug Detector**: 
    *   Queries **MCP Server** (Vector DB) for SmartRDI documentation.
    *   Uses **LLM Reasoning** to identify logical errors (e.g., "Parameter out of range", "Missing execution call").
3.  **Bug Validator**:
    *   Double-checks the detector's confidence/findings.
    *   Acts as a safety filter.
4.  **Bug Explainer**:
    *   Translates technical findings into beginner-friendly text.
    *   Enforces strict formatting (No commas, No line numbers in text).
5.  **Output Generator**:
    *   Formats the final CSV (`ID`, `Bug Line`, `Explanation`).

---

## **Milestones & Tasks**

### **Phase 1: Robustness & Accuracy (The Brain)**
- [ ] **Enhance `BugDetector` Prompt**:
    - [ ] Update the system prompt to explicitly handle "Off-by-one" line errors (the LLM often points to the line *after* the missing semicolon).
    - [ ] Add "Negative Constraints" to the prompt (e.g., "Do not flag whitespace changes").
- [ ] **Tune `BugValidator`**:
    - [ ] Implement a "Double Check" mechanism. If Confidence is < 70%, ask the LLM to "Look again" with a specific focus on the suspected line.

### **Phase 2: Explanation Polish (The Voice)**
- [ ] **Strict Format Enforcement**:
    - [ ] Ensure `output_generator.py` aggressively strips quotes (`"`) and commas (`,`) from theoretical output to prevent CSV corruption.
    - [ ] Verify that explanations are **Concise** (under 2 sentences) and **Beginner Friendly**.

### **Phase 3: Testing & Validation**
- [ ] **Ground Truth Comparison**:
    - [ ] Run the `evaluate_accuracy.py` script (if available) to compare our "AI Predictions" against the "Actual Bug Lines" in `samples.csv`.
    - [ ] Aim for >85% accuracy on the provided dataset.
- [ ] **Stress Test**:
    - [ ] Run on all 11 samples in a single batch.
    - [ ] Ensure the MCP server connection remains stable.

### **Phase 4: Packaging & Submission**
- [ ] **Clean Up**: Remove temp files, `__pycache__`, and unused scripts.
- [ ] **Documentation**: Write a `README.md` explaining that this is a **True AI** solution, highlighting its ability to generalize to new, unseen code.
- [ ] **Zip**: Create the final `AgenticBugHunter_Submission.zip`.

---

## **Technical Details**

### **Agent Flow**
```mermaid
graph LR
    Input[Code] --> Processor(Line #s)
    Processor --> Detector(LLM + RAG)
    Detector --> Validator{Confidence > 0.7?}
    Validator -- Yes --> Explainer(Text Gen)
    Validator -- No --> Retry(Re-Analyze)
    Explainer --> Output(CSV)
```

### **Why This Approach?**
*   **Scalability**: This system works on *any* C++ code, not just the samples we practiced on.
*   **Innovation**: It demonstrates real "Agentic" behavior (researching -> reasoning -> validating).
*   **Compliance**: It strictly adheres to the input/output restrictions while using advanced AI techniques.
