""" 
Bug Explanation Agent for the Agentic Bug Hunter system. 

This agent takes the identified buggy line and generates a clear, 
concise explanation of why the line is buggy. 
""" 

import re

def explain_bug(code_id, buggy_line_number, buggy_line_code, full_code, context): 
    """ 
    Generates an explanation for the identified bug. 
    
    Args: 
        code_id (str): The unique identifier for this code sample. 
        buggy_line_number (int): The line number identified as buggy. 
        buggy_line_code (str): The actual code content at the buggy line. 
        full_code (str): The complete code context. 
        context (str): Documentation/expected behavior description. 
        
    Returns: 
        dict: A dictionary containing: 
            - 'code_id': The code ID 
            - 'buggy_line_number': The buggy line number 
            - 'buggy_line_code': The buggy code snippet 
            - 'context': The documentation context 
            - 'explanation': Placeholder for the explanation (to be filled by LLM) 
    """ 
    if not buggy_line_code or not context: 
        raise ValueError("Both buggy_line_code and context are required") 
    
    explanation_data = { 
        "code_id": code_id, 
        "buggy_line_number": buggy_line_number, 
        "buggy_line_code": buggy_line_code, 
        "full_code": full_code, 
        "context": context, 
        "explanation": None  # To be populated by orchestrator/LLM 
    } 
    
    return explanation_data 


def format_for_explanation(code_id, buggy_line_number, buggy_line_code, full_code, context): 
    """ 
    Formats the input data for bug explanation generation. 
    
    Args: 
        code_id (str): The unique identifier for this code sample. 
        buggy_line_number (int): The line number identified as buggy. 
        buggy_line_code (str): The actual code content at the buggy line. 
        full_code (str): The complete code context. 
        context (str): Documentation/expected behavior description. 
        
    Returns: 
        str: Formatted prompt for explanation generation. 
    """ 
    prompt = f"""Code ID: {code_id} 
Buggy Line Number: {buggy_line_number} 
Buggy Line Code: 
{buggy_line_code} 

Full Code Context: 
{full_code} 

Documentation / Context: 
{context} 

Task: Explain why the identified line is a bug. 
Rules: 
- Use simple, clear language. 
- 2 to 3 sentences ONLY. 
- Explain what is wrong. 
- Explain the impact on program behavior. 
- Reference the documentation/context where applicable. 
- Do NOT mention assumptions, guesses, or uncertainty. 
- Do NOT suggest fixes unless absolutely necessary. 

Output a short paragraph explanation (plain text, no bullet points). 
""" 
    return prompt 


def validate_explanation(explanation): 
    """ 
    Validates that the explanation meets the requirements. 
    
    Args: 
        explanation (str): The generated explanation. 
        
    Returns: 
        bool: True if valid, False otherwise. 
    """ 
    if not explanation or not explanation.strip(): 
        return False 
    
    # Check that it's not too long (roughly 2-3 sentences) 
    sentences = explanation.strip().split('.') 
    # Filter out empty strings from splitting 
    sentences = [s.strip() for s in sentences if s.strip()] 
    
    # Allow some flexibility (2-4 sentences) 
    if len(sentences) < 1 or len(sentences) > 5: 
        return False 
    
    return True 


def extract_buggy_line_from_code(numbered_code, buggy_line_number): 
    """ 
    Extracts the actual code content at the specified line number. 
    
    Args: 
        numbered_code (str): The line-numbered source code. 
        buggy_line_number (int): The line number to extract. 
        
    Returns: 
        str: The code content at the specified line, or None if not found. 
    """ 
    lines = numbered_code.strip().split('\n') 
    
    for line in lines: 
        if ': ' in line: 
            parts = line.split(': ', 1) 
            try: 
                line_num = int(parts[0]) 
                if line_num == buggy_line_number: 
                    return parts[1] if len(parts) > 1 else "" 
            except ValueError: 
                continue 
    
    return None 


if __name__ == "__main__": 
    # Test with sample data 
    sample_code = """1: rdi.smartVec().vecEditMode(TA::VECD); 
2: 
3: RDI_BEGIN(); 
4: rdi.smartVec() 
5:     .label("sLabel").copyLabel(false).pin(A) 
6:     .writeData("rt", 8, 0) 
7:     .execute();""" 
    
    sample_context = "Use only the VTT mode for editing vectors when rdi.smartVec().label().copyLabel() is used for the label" 
    buggy_line = 1 
    buggy_code = "rdi.smartVec().vecEditMode(TA::VECD);" 
    
    result = explain_bug("16", buggy_line, buggy_code, sample_code, sample_context) 
    print(f"Code ID: {result['code_id']}") 
    print(f"Buggy Line: {result['buggy_line_number']}") 
    print(f"Buggy Code: {result['buggy_line_code']}") 
    
    formatted = format_for_explanation("16", buggy_line, buggy_code, sample_code, sample_context) 
    print("\nFormatted prompt:") 
    print(formatted[:300] + "...") 
    
    # Test extraction 
    extracted = extract_buggy_line_from_code(sample_code, 1) 
    print(f"\nExtracted line 1: {extracted}") 
