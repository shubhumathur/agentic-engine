"""Code review workflow tools - rule-based code analysis."""

from typing import Dict


def extract_functions_tool(state: Dict) -> Dict:
    """
    Extract function names from code.
    
    Expects state["code"] to be a string containing Python code.
    Returns a dict with "functions" (list of function names) and "num_functions".
    
    Args:
        state: The shared state dictionary
        
    Returns:
        Dict with "functions" and "num_functions" keys
    """
    code = state.get("code", "")
    if not isinstance(code, str):
        return {"functions": [], "num_functions": 0}
    
    functions = []
    # Naive parsing: split on "def " and extract function names
    parts = code.split("def ")
    for part in parts[1:]:  # Skip the part before the first "def "
        # Get the first line
        first_line = part.split("\n")[0]
        # Extract function name (text before "(")
        if "(" in first_line:
            func_name = first_line.split("(")[0].strip()
            if func_name:
                functions.append(func_name)
    
    return {
        "functions": functions,
        "num_functions": len(functions)
    }


def check_complexity_tool(state: Dict) -> Dict:
    """
    Compute a simple complexity score based on line count.
    
    Reads state["code"] and computes a toy complexity score.
    Returns a dict with "complexity_score".
    
    Args:
        state: The shared state dictionary
        
    Returns:
        Dict with "complexity_score" key
    """
    code = state.get("code", "")
    if not isinstance(code, str):
        return {"complexity_score": 0}
    
    lines = code.split("\n")
    # Filter out empty/whitespace-only lines
    nonempty_lines = [line for line in lines if line.strip()]
    # Cap complexity at 100
    complexity_score = min(len(nonempty_lines), 100)
    
    return {
        "complexity_score": complexity_score
    }


def detect_basic_issues_tool(state: Dict) -> Dict:
    """
    Detect basic code issues using simple heuristics.
    
    Checks for debug prints, TODO comments, and empty files.
    Returns a dict with "issues" (list) and "issue_count".
    
    Args:
        state: The shared state dictionary
        
    Returns:
        Dict with "issues" and "issue_count" keys
    """
    code = state.get("code", "")
    if not isinstance(code, str):
        return {"issues": [], "issue_count": 0}
    
    issues = []
    
    # Check for debug prints
    if "print(" in code:
        issues.append("Debug prints present")
    
    # Check for TODO comments
    if "TODO" in code.upper():
        issues.append("TODO comments present")
    
    # Check for empty file
    if not code.strip():
        issues.append("Empty file")
    
    return {
        "issues": issues,
        "issue_count": len(issues)
    }


def suggest_improvements_tool(state: Dict) -> Dict:
    """
    Generate improvement suggestions based on complexity and issues.
    
    Reads state["complexity_score"] and state["issue_count"].
    Computes a quality_score and returns suggestions.
    
    Args:
        state: The shared state dictionary
        
    Returns:
        Dict with "suggestions" and "quality_score" keys
    """
    complexity_score = state.get("complexity_score", 0)
    issue_count = state.get("issue_count", 0)
    
    suggestions = []
    
    # Generate suggestions based on complexity
    if complexity_score > 50:
        suggestions.append("Consider splitting large functions into smaller ones.")
    
    # Generate suggestions based on issues
    if issue_count > 0:
        suggestions.append("Resolve basic issues identified (prints, TODOs, etc.).")
    
    # Default suggestion if no issues
    if not suggestions:
        suggestions.append("Code looks good overall.")
    
    # Compute quality score
    # Start with 100, subtract penalties
    quality_score = 100.0
    quality_score -= complexity_score * 0.3
    quality_score -= issue_count * 5.0
    
    # Clamp to [0, 100] and convert to int
    quality_score = max(0, min(100, quality_score))
    quality_score = int(quality_score)
    
    return {
        "suggestions": suggestions,
        "quality_score": quality_score
    }


def evaluate_quality_tool(state: Dict) -> Dict:
    """
    Evaluate if code quality meets the threshold.
    
    Reads state["quality_threshold"] (defaults to 80) and state["quality_score"].
    Returns a dict with "quality_ok" boolean.
    
    Args:
        state: The shared state dictionary
        
    Returns:
        Dict with "quality_ok" key
    """
    quality_threshold = state.get("quality_threshold", 80)
    quality_score = state.get("quality_score", 0)
    
    quality_ok = quality_score >= quality_threshold
    
    return {
        "quality_ok": quality_ok
    }

