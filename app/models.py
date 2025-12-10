"""Pydantic models for graph definitions, requests, and responses."""

from datetime import datetime
from typing import Any, List
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class NodeDefinition(BaseModel):
    """Definition of a workflow node."""
    
    name: str  # Logical name of the node, e.g. "extract_functions"
    tool_name: str  # Name of tool in registry, e.g. "extract_functions_tool"


class EdgeDefinition(BaseModel):
    """Definition of an edge connecting two nodes."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "source": "node_a",
                "target": "node_b",
                "condition_key": "status",
                "condition_value": "success"
            }
        }
    )
    
    source: str  # Name of source node
    target: str  # Name of target node
    condition_key: str | None = None  # Key in shared state to check (optional)
    condition_value: Any | None = None  # Expected value for the condition (optional)


class GraphCreateRequest(BaseModel):
    """Request to create a new workflow graph."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "start_node": "extract_functions",
                "nodes": [
                    {"name": "extract_functions", "tool_name": "extract_functions_tool"}
                ],
                "edges": [
                    {"source": "extract_functions", "target": "check_complexity"}
                ]
            }
        }
    )
    
    nodes: List[NodeDefinition]
    edges: List[EdgeDefinition]
    start_node: str


class GraphCreateResponse(BaseModel):
    """Response after creating a graph."""
    
    graph_id: UUID


class RunRequest(BaseModel):
    """Request to run a workflow graph."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "graph_id": "123e4567-e89b-12d3-a456-426614174000",
                "initial_state": {
                    "code": "def hello():\n    print('world')",
                    "quality_threshold": 80
                }
            }
        }
    )
    
    graph_id: UUID
    initial_state: dict[str, Any]


class RunLogEntry(BaseModel):
    """Entry in the execution log for a single node execution."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "node": "extract_functions",
                "state_snapshot": {"code": "...", "functions": ["hello"]},
                "timestamp": "2024-01-01T12:00:00Z"
            }
        }
    )
    
    node: str  # Node name that just executed
    state_snapshot: dict[str, Any]  # Deep copy of state after executing this node
    timestamp: datetime  # Time when node completed


class RunResult(BaseModel):
    """Result of executing a workflow graph."""
    
    run_id: UUID
    final_state: dict[str, Any]
    log: List[RunLogEntry]


class RunStateResponse(BaseModel):
    """Response for querying the state of a workflow run."""
    
    run_id: UUID
    final_state: dict[str, Any] | None
    log: List[RunLogEntry]
    finished: bool

