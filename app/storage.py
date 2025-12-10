"""In-memory storage for graphs and runs."""

from typing import Dict
from uuid import UUID

from app.models import GraphCreateRequest, RunResult


# In-memory storage dictionaries
graphs: Dict[UUID, GraphCreateRequest] = {}
runs: Dict[UUID, RunResult] = {}


def save_graph(graph_id: UUID, graph: GraphCreateRequest) -> None:
    """Save a graph definition."""
    graphs[graph_id] = graph


def get_graph(graph_id: UUID) -> GraphCreateRequest | None:
    """Retrieve a graph definition by ID."""
    return graphs.get(graph_id)


def save_run(run_id: UUID, result: RunResult) -> None:
    """Save a run result."""
    runs[run_id] = result


def get_run(run_id: UUID) -> RunResult | None:
    """Retrieve a run result by ID."""
    return runs.get(run_id)

