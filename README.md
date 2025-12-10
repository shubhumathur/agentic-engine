# AI Workflow Engine

A minimal **LangGraph-like workflow engine** built with FastAPI. This engine allows you to define workflows as graphs of nodes connected by edges, with support for shared state, conditional branching, and looping.

## Project Overview

This project implements a simplified workflow orchestration system where:

- **Nodes** are Python functions (tools) that read and modify a shared state dictionary
- **Edges** define the execution flow between nodes
- **State** is a shared dictionary that flows from one node to another
- **Branching** is supported via conditional edges (e.g., `if state["key"] == value`)
- **Looping** is supported by edges that point back to earlier nodes

The engine includes a demo workflow: a **Code Review mini-agent** that analyzes Python code for complexity, issues, and quality.

## Tech Stack

- **Python 3.10+** (with type hints throughout)
- **FastAPI** - Modern, fast web framework for building APIs
- **Pydantic** - Data validation using Python type annotations
- **Uvicorn** - ASGI server for running FastAPI

## Installation & Running

1. **Create a virtual environment** (recommended):

```bash
python -m venv .venv
```

2. **Activate the virtual environment**:

   - On Windows:
     ```bash
     .venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source .venv/bin/activate
     ```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

4. **Run the server**:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

5. **Access API documentation**:

   - Interactive Swagger UI: `http://127.0.0.1:8000/docs`
   - Alternative ReDoc: `http://127.0.0.1:8000/redoc`

## API Endpoints

### 1. `POST /graph/create`

Create a new workflow graph definition.

**Request Body:**
```json
{
  "start_node": "extract_functions",
  "nodes": [
    { "name": "extract_functions", "tool_name": "extract_functions_tool" },
    { "name": "check_complexity", "tool_name": "check_complexity_tool" },
    { "name": "detect_basic_issues", "tool_name": "detect_basic_issues_tool" },
    { "name": "suggest_improvements", "tool_name": "suggest_improvements_tool" },
    { "name": "evaluate_quality", "tool_name": "evaluate_quality_tool" }
  ],
  "edges": [
    { "source": "extract_functions", "target": "check_complexity" },
    { "source": "check_complexity", "target": "detect_basic_issues" },
    { "source": "detect_basic_issues", "target": "suggest_improvements" },
    { "source": "suggest_improvements", "target": "evaluate_quality" },
    {
      "source": "evaluate_quality",
      "target": "suggest_improvements",
      "condition_key": "quality_ok",
      "condition_value": false
    }
  ]
}
```

**Response:**
```json
{
  "graph_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

### 2. `POST /graph/run`

Execute a workflow graph with an initial state.

**Request Body:**
```json
{
  "graph_id": "123e4567-e89b-12d3-a456-426614174000",
  "initial_state": {
    "code": "def hello():\n    print('world')\n    # TODO: add error handling",
    "quality_threshold": 80
  }
}
```

**Response:**
```json
{
  "run_id": "456e7890-e89b-12d3-a456-426614174001",
  "final_state": {
    "code": "...",
    "functions": ["hello"],
    "num_functions": 1,
    "complexity_score": 3,
    "issues": ["Debug prints present", "TODO comments present"],
    "issue_count": 2,
    "suggestions": ["Resolve basic issues identified..."],
    "quality_score": 88,
    "quality_ok": true,
    "quality_threshold": 80
  },
  "log": [
    {
      "node": "extract_functions",
      "state_snapshot": {...},
      "timestamp": "2024-01-01T12:00:00Z"
    },
    ...
  ]
}
```

### 3. `GET /graph/state/{run_id}`

Retrieve the execution state and log for a completed run.

**Response:**
```json
{
  "run_id": "456e7890-e89b-12d3-a456-426614174001",
  "final_state": {...},
  "log": [...],
  "finished": true
}
```

## Example: Code Review Workflow

The included code review workflow demonstrates:

1. **Extract functions** - Parses Python code to find function definitions
2. **Check complexity** - Computes a simple complexity score based on line count
3. **Detect basic issues** - Identifies common issues (debug prints, TODOs, empty files)
4. **Suggest improvements** - Generates suggestions and computes a quality score
5. **Evaluate quality** - Checks if quality meets the threshold
6. **Loop** - If quality is below threshold, loops back to suggest improvements

### Complete Example

```python
import requests

BASE_URL = "http://127.0.0.1:8000"

# 1. Create the graph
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

response = requests.post(f"{BASE_URL}/graph/create", json=graph_def)
graph_id = response.json()["graph_id"]

# 2. Run the graph
run_request = {
    "graph_id": graph_id,
    "initial_state": {
        "code": "def foo():\n    print('hi')\n    # TODO: refactor\n",
        "quality_threshold": 80
    }
}

response = requests.post(f"{BASE_URL}/graph/run", json=run_request)
result = response.json()

print(f"Run ID: {result['run_id']}")
print(f"Final Quality Score: {result['final_state']['quality_score']}")
print(f"Quality OK: {result['final_state']['quality_ok']}")
print(f"Number of steps: {len(result['log'])}")
```

## Design Notes

### Tool Registry Pattern

Tools are registered in a `ToolRegistry` that maps string names to Python callables. Each tool:
- Takes the current state dictionary as input
- Returns either:
  - A dictionary of updates to merge into the state, OR
  - `None` if it directly mutates the state

### Graph Runner

The `GraphRunner` executes graphs step-by-step:
1. Starts at the `start_node`
2. Executes the node's tool function
3. Updates the shared state
4. Determines the next node based on edges and conditions
5. Repeats until no more nodes or max_steps reached

### Branching

Conditional edges use `condition_key` and `condition_value`:
- If `condition_key` is `None` → unconditional edge (always taken if no conditional edges match)
- If `condition_key` is set → edge is only taken if `state[condition_key] == condition_value`

### Looping

Loops are implemented simply by having edges that point back to earlier nodes. The runner will continue until:
- No outgoing edges are found, OR
- A condition prevents the loop from continuing, OR
- `max_steps` is reached (safety limit)

### Storage

Currently, graphs and runs are stored in-memory using Python dictionaries. The code is structured to allow easy swapping to a database (SQLite, PostgreSQL, etc.) in the future.

## Future Improvements

With more time, I would add:

1. **Async Execution** - Support async/await tools and background execution for long-running workflows
2. **Persistent Storage** - Replace in-memory storage with SQLite or PostgreSQL
3. **WebSocket Streaming** - Stream execution logs in real-time via WebSocket
4. **Richer Conditions** - Support more complex condition expressions (e.g., `state["score"] > 50`)
5. **Error Handling** - Better error recovery, retry logic, and error state management
6. **Workflow Templates** - Pre-defined workflow templates for common use cases
7. **State Versioning** - Track state changes with version history
8. **Parallel Execution** - Support parallel node execution where dependencies allow
9. **Workflow Visualization** - Generate visual graphs of workflow definitions
10. **Additional Workflows** - More example workflows (data pipelines, summarization, etc.)

## Project Structure

```
ai-workflow-engine/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app + endpoints
│   ├── models.py            # Pydantic models
│   ├── storage.py           # In-memory storage
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── registry.py      # Tool registry
│   │   └── runner.py        # Graph execution engine
│   └── workflows/
│       ├── __init__.py
│       └── code_review.py   # Code review workflow tools
├── requirements.txt
└── README.md
```

## License

This project is created for educational purposes as part of an AI Engineering assignment.

