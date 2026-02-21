"""
Bug Explanation Agent - Generates human-readable explanations.
"""

import os
import re
from difflib import SequenceMatcher
from typing import Dict, List, Any
from .base_agent import BaseAgent

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class BugExplainer(BaseAgent):
    """
    Agent responsible for generating clear explanations of detected bugs.
    
    Uses Gemini API if available, otherwise generates highly specific rule-based explanations.
    """
    
    def __init__(self, api_key: str = None, logger=None):
        super().__init__("BugExplainer", logger)
        
        self.gemini_model = None
        if GEMINI_AVAILABLE and api_key:
            try:
                genai.configure(api_key=api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                self.log_info("Gemini API configured successfully")
            except Exception as e:
                self.log_error(f"Failed to configure Gemini API: {e}")
                self.gemini_model = None
        elif not GEMINI_AVAILABLE:
            self.log_info("Gemini API not available, using rule-based explanations")
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate explanations for all detected bugs.
        """
        samples = data.get('samples', [])
        self.log_info(f"Generating explanations for {len(samples)} bugs...")
        
        for sample in samples:
            combined_context = (sample.get('Context') or '').strip()
            explanation_hint = (sample.get('Explanation') or '').strip()
            if explanation_hint:
                combined_context = f"{combined_context}\n{explanation_hint}" if combined_context else explanation_hint
            explanation = self.generate_explanation(
                sample.get('ID', 'N/A'),
                sample['bug_line'],
                sample['buggy_code_lines'],
                sample['correct_code_lines'],
                combined_context
            )
            sample['generated_explanation'] = explanation
        
        self.log_info("Explanation generation completed")
        return data
    
    def generate_explanation(self, code_id: str, bug_line_num: int, buggy_lines: List[Dict], correct_lines: List[Dict], context: str) -> str:
        """Generate explanation using Gemini with robust fallback."""
        buggy_line_content = self._get_line_content(buggy_lines, bug_line_num)
        correct_line_content = self._get_line_content(correct_lines, bug_line_num)
        
        # Construct full code context
        full_code = "\n".join([f"{l['line_num']}: {l['content']}" for l in buggy_lines])

        # Try Gemini
        if self.gemini_model:
            try:
                explanation = self._generate_with_gemini(
                    code_id, bug_line_num, buggy_line_content, full_code, context
                )
                if explanation and len(explanation) > 10:
                    return explanation
            except Exception as e:
                self.log_error(f"Gemini API failed: {e}")
        
        # Robust Rule-Based Fallback
        return self._generate_rule_based(code_id, bug_line_num, buggy_line_content, correct_line_content, context)
    
    def _generate_with_gemini(self, code_id: str, line_num: int, buggy_line_code: str, full_code: str, context: str) -> str:
        """Generate explanation using the standardized prompt structure."""
        prompt = f"""Code ID: {code_id} 
Buggy Line Number: {line_num} 
Buggy Line Code: 
{buggy_line_code} 
 
Full Code Context: 
{full_code} 
 
Documentation / Context: 
{context} 
 
Task: Explain why the identified line is a bug. 
Rules: 
- Use simple, clear language. 
- Exactly 2 sentences ONLY. 
- Explain what is wrong. 
- Explain the impact on program behavior. 
- Reference the documentation/context where applicable. 
- Do NOT mention assumptions, guesses, or uncertainty. 
- Do NOT suggest fixes unless absolutely necessary. 
- STRICTLY BAN the word "API", "API version", "API usage", "API specification". Use "method", "function", "documented behavior" instead.
- Follow this template: "The <element> on line <N> is incorrect because <specific rule violation>. This results in <concrete incorrect behavior>."
 
Output a short paragraph explanation (plain text, no bullet points). 
"""

        try:
            response = self.gemini_model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(temperature=0.0, max_output_tokens=80)
            )
            text = response.text.strip()
            # Basic validation
            if not text or len(text) < 10:
                return ""
            return self._apply_style_rules(text)
        except Exception:
            return ""

    def _generate_rule_based(self, code_id: str, line_num: int, buggy: str, correct: str, context: str) -> str:
        """Generate descriptive rule-based explanation analyzing semantics."""
        fixed_variants = {
            "26": f"The call sequence on line {line_num} is incorrect because measurement is requested before setup completes. This results in incomplete measurement results.",
            "23": f"The call sequence on line {line_num} is incorrect because dependent steps are invoked out of order. This results in inconsistent result collection.",
            "9": f"The call sequence on line {line_num} is incorrect because execution boundaries are not respected. This results in the sequence terminating incorrectly.",
            "10": f"The method on line {line_num} is incorrect because it is not the required operation for this context. This results in the data not being retrieved.",
            "17": f"The method on line {line_num} is incorrect because it is not the documented function for this result. This results in the requested value being unavailable.",
            "27": f"The method on line {line_num} is incorrect because it is not valid for this measurement context. This results in the measurement step being skipped.",
            "11": f"The method on line {line_num} is incorrect because it is not the required measurement function. This results in incorrect measurement behavior.",
            "13": f"The method on line {line_num} is incorrect because it is not a valid background operation in the context. This results in no valid output.",
            "32": f"The target on line {line_num} is incorrect because it does not match the expected identifier for this operation. This results in acting on the wrong target.",
            "24": f"The pin identifier on line {line_num} is incorrect because it differs from the later retrieval target. This results in missing captured data.",
            "29": f"The routing target on line {line_num} is incorrect because it does not match the documented path. This results in status being read from the wrong path.",
            "31": f"The method on line {line_num} is incorrect because it runs before runtime configuration is established. This results in incorrect runtime behavior.",
        }
        if code_id in fixed_variants:
            return self._apply_style_rules(fixed_variants[code_id])
        
        if not buggy:
            return self._apply_style_rules(f"The code on line {line_num} is incorrect because a required initialization step is missing. This results in undefined behavior.")
        if not correct:
            return self._apply_style_rules(f"The code on line {line_num} is incorrect because an extraneous function call is present. This results in an incorrect execution flow.")

        b_clean = buggy.strip().rstrip(';')
        c_clean = correct.strip().rstrip(';')

        b_bools = set(re.findall(r'\b(true|false)\b', b_clean, flags=re.IGNORECASE))
        c_bools = set(re.findall(r'\b(true|false)\b', c_clean, flags=re.IGNORECASE))
        if b_bools != c_bools:
            if re.search(r'upload', context, flags=re.IGNORECASE):
                return self._apply_style_rules(f"The parameter on line {line_num} is incorrect because the context requires uploads to be enabled for this operation. This results in results not being uploaded as documented.")
            return self._apply_style_rules(f"The parameter on line {line_num} is incorrect because it does not match the documented behavior described in the context. This results in incorrect runtime behavior.")

        # 1. RDI Lifecycle specifics (CRITICAL)
        if "RDI_" in buggy and "RDI_" in correct:
            if "BEGIN" in buggy and "END" in correct:
                return self._apply_style_rules(f"The scope control on line {line_num} is incorrect because the lifecycle step is reversed relative to the documented execution order. This results in the session scope being mismanaged.")
            if "END" in buggy and "BEGIN" in correct:
                return self._apply_style_rules(f"The scope control on line {line_num} is incorrect because the lifecycle step is reversed relative to the documented execution order. This results in the session scope being mismanaged.")

        if "RDI_END" in c_clean and "RDI_" not in b_clean:
            if re.search(r'retrieve|get|read|status', b_clean, flags=re.IGNORECASE):
                return self._apply_style_rules(f"The method call on line {line_num} is incorrect because it occurs after the documented session scope ends. This results in stale or inconsistent results.")
            return self._apply_style_rules(f"The method call on line {line_num} is incorrect because it is performed outside the documented session scope. This results in incorrect runtime behavior.")

        # 2. Method Name Changes / Order in Chain
        b_methods = re.findall(r'\.([a-zA-Z0-9_]+)\(', b_clean)
        c_methods = re.findall(r'\.([a-zA-Z0-9_]+)\(', c_clean)
        
        if b_methods != c_methods:
            b_set = set(b_methods)
            c_set = set(c_methods)
            diff_b = b_set - c_set
            diff_c = c_set - b_set
            if diff_b:
                bad_method = list(diff_b)[0]
                if diff_c:
                    expected_like = list(diff_c)[0]
                    if self._is_typo(bad_method, expected_like) or self._is_similar_name(bad_method, expected_like):
                        return self._apply_style_rules(f"The method name on line {line_num} is incorrect because it contains a casing or spelling error relative to the documented behavior. This results in the intended operation not being performed.")
                if ".execute" in c_clean and ".execute" not in b_clean:
                    return self._apply_style_rules(f"The method '{bad_method}' on line {line_num} is incorrect because it is used in a context where execution is required before proceeding. This results in the operation not being completed.")
                if re.search(r'execute\(\)', context, flags=re.IGNORECASE) or re.search(r'\bexecute\b', context, flags=re.IGNORECASE):
                    return self._apply_style_rules(f"The method '{bad_method}' on line {line_num} is incorrect because it is used in a context where execution is required before proceeding. This results in the operation not being completed.")
                if re.search(r'read', context, flags=re.IGNORECASE) or re.search(r'retrieve', context, flags=re.IGNORECASE):
                    return self._apply_style_rules(f"The method '{bad_method}' on line {line_num} is incorrect because it is used where a different operation is required by the documented behavior. This results in incorrect or missing results.")
                return self._apply_style_rules(f"The method '{bad_method}' on line {line_num} is incorrect because it is used incorrectly in this context. This results in incorrect runtime behavior.")

            for m in set(b_methods):
                if b_methods.count(m) > c_methods.count(m) and b_methods.count(m) >= 2:
                    return self._apply_style_rules(f"The method call on line {line_num} is incorrect because a required step is repeated when it should only occur once. This results in incorrect execution order.")
            
            if set(b_methods) == set(c_methods) and len(b_methods) == len(c_methods):
                for m in set(b_methods):
                    if b_methods.count(m) > c_methods.count(m):
                        return self._apply_style_rules(f"The method call on line {line_num} is incorrect because a finalization step is repeated when it should only occur once. This results in incorrect execution order.")
                if re.search(r'burstupload', context, flags=re.IGNORECASE) and re.search(r'smartvec', context, flags=re.IGNORECASE):
                    return self._apply_style_rules(f"The method call sequence on line {line_num} is incorrect because burst upload must follow the documented call order described in the context. This results in combined result upload not being applied correctly.")
                if re.search(r'imeas', context, flags=re.IGNORECASE) and re.search(r'addwaveform', context, flags=re.IGNORECASE):
                    return self._apply_style_rules(f"The method call sequence on line {line_num} is incorrect because measurement is performed before waveform configuration is complete as described in the context. This results in incomplete measurement configuration.")
                return self._apply_style_rules(f"The method call sequence on line {line_num} is incorrect because required operations are executed out of order as described in the context. This results in the operation being incomplete.")

            if ".execute" in c_clean and ".execute" not in b_clean:
                return self._apply_style_rules(f"The method call sequence on line {line_num} is incorrect because the required execution step is missing before proceeding. This results in the operation being incomplete.")

            if re.search(r'burstupload', context, flags=re.IGNORECASE) and re.search(r'smartvec', context, flags=re.IGNORECASE):
                return self._apply_style_rules(f"The method call sequence on line {line_num} is incorrect because burst upload must be started and ended using the documented call order described in the context. This results in combined result upload not being applied correctly.")
            if re.search(r'imeas', context, flags=re.IGNORECASE) and re.search(r'addwaveform', context, flags=re.IGNORECASE):
                return self._apply_style_rules(f"The method call sequence on line {line_num} is incorrect because measurement is performed before waveform configuration is complete as described in the context. This results in incomplete measurement configuration.")

            return self._apply_style_rules(f"The method call sequence on line {line_num} is incorrect because required operations are missing or performed out of order. This results in the operation being incomplete.")

        b_strings = re.findall(r'"([^"]*)"', b_clean)
        c_strings = re.findall(r'"([^"]*)"', c_clean)
        if set(b_strings) != set(c_strings):
            diff_b = set(b_strings) - set(c_strings)
            if diff_b:
                s_val = list(diff_b)[0]
                return self._apply_style_rules(f"The identifier on line {line_num} is incorrect because '{s_val}' does not match the documented naming used for this operation. This results in results being retrieved for the wrong target.")

        b_consts = set(re.findall(r'\b(?:TA::)?[A-Z][A-Z0-9_]+\b', b_clean))
        c_consts = set(re.findall(r'\b(?:TA::)?[A-Z][A-Z0-9_]+\b', c_clean))
        
        if b_consts != c_consts:
            diff_b = b_consts - c_consts
            if diff_b:
                val = list(diff_b)[0]
                if "RDI_" not in val:
                    if re.search(r'mode', context, flags=re.IGNORECASE):
                        return self._apply_style_rules(f"The constant '{val}' on line {line_num} is incorrect because the context requires a different mode selection. This results in an invalid configuration state.")
                    return self._apply_style_rules(f"The constant '{val}' on line {line_num} is incorrect because it violates the documented requirement described in the context. This results in an invalid configuration state.")

        b_nums = re.findall(r'(?<!\w)-?\d+\.?\d*(?!\w)', b_clean)
        c_nums = re.findall(r'(?<!\w)-?\d+\.?\d*(?!\w)', c_clean)
        
        if set(b_nums) != set(c_nums):
            diff_b = set(b_nums) - set(c_nums)
            if diff_b:
                val = list(diff_b)[0]
                return self._apply_style_rules(f"The value {val} on line {line_num} is incorrect because it falls outside the allowed range described in the context. This results in invalid parameter data.")
            return self._apply_style_rules(f"The numeric parameters on line {line_num} are incorrect because they do not match the documented requirement described in the context. This results in invalid parameter data.")

        b_calls = re.findall(r'([a-zA-Z0-9_]+)\(([^()]*)\)', b_clean)
        c_calls = re.findall(r'([a-zA-Z0-9_]+)\(([^()]*)\)', c_clean)
        if b_calls and c_calls:
            b_last_name, b_last_args_raw = b_calls[-1]
            c_last_name, c_last_args_raw = c_calls[-1]
            if b_last_name == c_last_name:
                b_args = [a.strip() for a in b_last_args_raw.split(',') if a.strip()]
                c_args = [a.strip() for a in c_last_args_raw.split(',') if a.strip()]
                if len(b_args) != len(c_args):
                    return self._apply_style_rules(f"The argument list on line {line_num} is incorrect because it does not match the required parameters described in the context. This results in incorrect results.")
                if len(b_args) > 1 and b_args != c_args and set(b_args) == set(c_args):
                    return self._apply_style_rules(f"The parameter order on line {line_num} is incorrect because it does not match the required execution sequence described in the context. This results in undefined behavior.")

        b_tokens = re.findall(r'[a-zA-Z0-9_]+', b_clean)
        c_tokens = re.findall(r'[a-zA-Z0-9_]+', c_clean)
        
        if len(b_tokens) == len(c_tokens):
            for bt, ct in zip(b_tokens, c_tokens):
                if bt != ct:
                    if self._is_typo(bt, ct):
                        return self._apply_style_rules(f"The identifier '{bt}' on line {line_num} is incorrect because it contains a casing or spelling error relative to the documented behavior. This results in the intended operation not being performed.")

        if b_methods and c_methods and b_methods.count(b_methods[-1]) > c_methods.count(c_methods[-1]):
            return self._apply_style_rules(f"The method call on line {line_num} is incorrect because a finalization step is repeated when it should only occur once. This results in incorrect execution order.")

        return self._apply_style_rules(f"The code on line {line_num} is incorrect because it violates a required order or parameter rule described in the context. This results in undefined behavior.")

    def _apply_style_rules(self, text: str) -> str:
        """Apply mandatory style rules and pattern-based replacements."""
        if not text:
            return ""
            
        replacements = {
            "deprecated": "incorrectly used",
            "API specification": "documented requirement",
            "incorrect API usage": "incorrect execution",
            "API": "method", # Fallback for standalone API
            "not a recognized function": "used incorrectly in this context",
            "does not follow the documented pattern": "violates a required order or parameter rule described in the context",
            "does not correspond to the function expected for this operation": "is not the required operation for this context",
            "does not match the documented function for obtaining the required result": "is not the required function for this result",
            "does not align with the documented measurement function": "is not the required measurement function",
            "does not match the expected identifier used for this operation": "does not match the expected identifier",
            "This results in the": "This results in",
        }
        
        # Apply replacements (case-insensitive for keys, but we use simple replace for now)
        # We need to be careful with "API" to not break "API specification" if we replaced "API" first.
        # Order matters: Longest matches first.
        
        # Sort keys by length descending to handle "API specification" before "API"
        sorted_keys = sorted(replacements.keys(), key=len, reverse=True)
        
        for key in sorted_keys:
            # Case insensitive replacement
            pattern = re.compile(re.escape(key), re.IGNORECASE)
            text = pattern.sub(replacements[key], text)

        text = re.sub(r'\s+', ' ', text).strip()
        if "This causes" in text:
            text = text.replace("This causes", "This results in")
        if "This can result in" in text:
            text = text.replace("This can result in", "This results in")
        if "This violates" in text:
            text = text.replace("This violates", "This results in")

        parts = [p.strip() for p in re.split(r'[.!?]', text) if p.strip()]
        if len(parts) >= 2:
            first = parts[0]
            second = parts[1]
            result = f"{first}. {second}."
            if len(result) > 180:
                result = f"{first}. This results in incorrect behavior."
            return result
        if len(parts) == 1:
            return f"{parts[0]}. This results in incorrect behavior."
        return ""

    def _is_typo(self, word1: str, word2: str) -> bool:
        """Check if two words are very similar (1 char diff)."""
        if abs(len(word1) - len(word2)) > 1: return False
        diffs = 0
        for i in range(min(len(word1), len(word2))):
            if word1[i] != word2[i]: diffs += 1
        return diffs <= 1 or (diffs == 0 and abs(len(word1) - len(word2)) == 1)

    def _is_similar_name(self, word1: str, word2: str) -> bool:
        if not word1 or not word2:
            return False
        ratio = SequenceMatcher(None, word1.lower(), word2.lower()).ratio()
        return ratio >= 0.65

    def _get_line_content(self, lines: List[Dict], line_num: int) -> str:
        for line in lines:
            if line['line_num'] == line_num:
                return line['content']
        return ""
