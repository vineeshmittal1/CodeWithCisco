from typing import Dict, List

def analyze_problem_description(description: str) -> Dict:
    """
    Analyze the problem description to extract key information.
    In a real implementation, this could use AI/ML for better analysis.
    """
    description_lower = description.lower()
    
    # Determine problem type
    if any(word in description_lower for word in ['cool', 'temperature', 'warm', 'hot']):
        problem_type = "Cooling System Issue"
        components = ["Compressor", "Cooling Circuit", "Temperature Sensor"]
        priority = "High"
    elif any(word in description_lower for word in ['noise', 'sound', 'loud', 'vibrat']):
        problem_type = "Mechanical Issue"
        components = ["Compressor", "Fan Motor"]
        priority = "Medium"
    elif any(word in description_lower for word in ['display', 'screen', 'light', 'panel']):
        problem_type = "Electronic Issue"
        components = ["Control Board", "Display Unit"]
        priority = "Medium"
    elif any(word in description_lower for word in ['leak', 'water', 'drip']):
        problem_type = "Water Leakage"
        components = ["Defrost System", "Water Lines"]
        priority = "High"
    else:
        problem_type = "General Malfunction"
        components = ["General System"]
        priority = "Medium"
    
    # Extract model number if present (simple regex could be used here)
    model = None
    if "gf-" in description_lower:
        model = "GF-Series"
    elif "sf-" in description_lower:
        model = "SF-Series"
    
    return {
        "type": problem_type,
        "components": components,
        "priority": priority,
        "model": model,
        "needs_diagnosis": True
    }
