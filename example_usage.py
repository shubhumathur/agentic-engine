"""Example script demonstrating how to use the AI Workflow Engine API."""

import json
import requests

BASE_URL = "http://127.0.0.1:8000"


def main():
    """Run a complete example workflow."""
    
    print("=" * 60)
    print("AI Workflow Engine - Code Review Example")
    print("=" * 60)
    
    # 1. Define the code review graph
    graph_def = {
        "start_node": "extract_functions",
        "nodes": [
            {"name": "extract_functions", "tool_name": "extract_functions_tool"},
            {"name": "check_complexity", "tool_name": "check_complexity_tool"},
            {"name": "detect_basic_issues", "tool_name": "detect_basic_issues_tool"},
            {"name": "suggest_improvements", "tool_name": "suggest_improvements_tool"},
            {"name": "evaluate_quality", "tool_name": "evaluate_quality_tool"}
        ],
        "edges": [
            {"source": "extract_functions", "target": "check_complexity"},
            {"source": "check_complexity", "target": "detect_basic_issues"},
            {"source": "detect_basic_issues", "target": "suggest_improvements"},
            {"source": "suggest_improvements", "target": "evaluate_quality"},
            {
                "source": "evaluate_quality",
                "target": "suggest_improvements",
                "condition_key": "quality_ok",
                "condition_value": False
            }
        ]
    }
    
    print("\n1. Creating graph...")
    try:
        response = requests.post(f"{BASE_URL}/graph/create", json=graph_def)
        response.raise_for_status()
        graph_id = response.json()["graph_id"]
        print(f"   ✓ Graph created with ID: {graph_id}")
    except requests.exceptions.ConnectionError:
        print("   ✗ Error: Could not connect to server.")
        print("   Make sure the server is running: uvicorn app.main:app --reload")
        return
    except Exception as e:
        print(f"   ✗ Error creating graph: {e}")
        return
    
    # 2. Define initial state with sample code
    sample_code = """def calculate_total(items):
    total = 0
    for item in items:
        total += item.price
    print(f"Total: {total}")
    # TODO: Add tax calculation
    return total

def process_order(order):
    items = order.items
    total = calculate_total(items)
    print(f"Order total: {total}")
    return total
"""
    
    run_request = {
        "graph_id": graph_id,
        "initial_state": {
            "code": sample_code,
            "quality_threshold": 80
        }
    }
    
    print("\n2. Running workflow...")
    try:
        response = requests.post(f"{BASE_URL}/graph/run", json=run_request)
        response.raise_for_status()
        result = response.json()
        run_id = result["run_id"]
        print(f"   ✓ Workflow completed with run ID: {run_id}")
    except Exception as e:
        print(f"   ✗ Error running workflow: {e}")
        return
    
    # 3. Display results
    print("\n3. Results:")
    print("-" * 60)
    final_state = result["final_state"]
    
    print(f"\nFunctions found: {final_state.get('num_functions', 0)}")
    if final_state.get("functions"):
        print(f"  → {', '.join(final_state['functions'])}")
    
    print(f"\nComplexity Score: {final_state.get('complexity_score', 0)}")
    
    print(f"\nIssues detected: {final_state.get('issue_count', 0)}")
    if final_state.get("issues"):
        for issue in final_state["issues"]:
            print(f"  → {issue}")
    
    print(f"\nQuality Score: {final_state.get('quality_score', 0)}")
    print(f"Quality OK: {final_state.get('quality_ok', False)}")
    
    print(f"\nSuggestions:")
    for suggestion in final_state.get("suggestions", []):
        print(f"  → {suggestion}")
    
    print(f"\nExecution Log:")
    print(f"  → Total steps: {len(result['log'])}")
    for i, log_entry in enumerate(result["log"], 1):
        print(f"    Step {i}: {log_entry['node']}")
    
    # 4. Query run state
    print("\n4. Querying run state...")
    try:
        response = requests.get(f"{BASE_URL}/graph/state/{run_id}")
        response.raise_for_status()
        state_response = response.json()
        print(f"   ✓ Run finished: {state_response['finished']}")
        print(f"   ✓ Log entries: {len(state_response['log'])}")
    except Exception as e:
        print(f"   ✗ Error querying state: {e}")
    
    print("\n" + "=" * 60)
    print("Example completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()

