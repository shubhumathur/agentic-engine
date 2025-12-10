"""FastAPI application with workflow engine endpoints."""

import logging
from uuid import UUID

from fastapi import FastAPI, HTTPException

from app import storage
from app.engine.registry import ToolRegistry
from app.engine.runner import GraphRunner
from app.models import (
    GraphCreateRequest,
    GraphCreateResponse,
    RunRequest,
    RunResult,
    RunStateResponse,
)
from app.workflows import code_review

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize tool registry and register code review tools
registry = ToolRegistry()
registry.register("extract_functions_tool", code_review.extract_functions_tool)
registry.register("check_complexity_tool", code_review.check_complexity_tool)
registry.register("detect_basic_issues_tool", code_review.detect_basic_issues_tool)
registry.register("suggest_improvements_tool", code_review.suggest_improvements_tool)
registry.register("evaluate_quality_tool", code_review.evaluate_quality_tool)

# Initialize graph runner
runner = GraphRunner(registry)

# Create FastAPI app
app = FastAPI(
    title="AI Workflow Engine",
    description="A minimal LangGraph-like workflow engine for executing agent workflows",
    version="1.0.0"
)


@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "message": "AI Workflow Engine API",
        "version": "1.0.0",
        "docs": "/docs",
        "registered_tools": registry.list_tools()
    }


@app.post("/graph/create", response_model=GraphCreateResponse)
def create_graph(graph_req: GraphCreateRequest) -> GraphCreateResponse:
    """
    Create a new workflow graph.
    
    Args:
        graph_req: Graph definition with nodes, edges, and start node
        
    Returns:
        GraphCreateResponse with the generated graph_id
    """
    from uuid import uuid4
    
    graph_id = uuid4()
    storage.save_graph(graph_id, graph_req)
    logger.info(f"Created graph with id={graph_id}, nodes={len(graph_req.nodes)}, edges={len(graph_req.edges)}")
    
    return GraphCreateResponse(graph_id=graph_id)


@app.post("/graph/run", response_model=RunResult)
def run_graph(req: RunRequest) -> RunResult:
    """
    Execute a workflow graph with the given initial state.
    
    Args:
        req: Run request with graph_id and initial_state
        
    Returns:
        RunResult with final state and execution log
        
    Raises:
        HTTPException: If graph not found or execution fails
    """
    graph = storage.get_graph(req.graph_id)
    if graph is None:
        raise HTTPException(status_code=404, detail=f"Graph with id {req.graph_id} not found")
    
    try:
        result = runner.run(graph, req.initial_state)
        storage.save_run(result.run_id, result)
        logger.info(f"Completed graph execution with run_id={result.run_id}")
        return result
    except Exception as e:
        logger.error(f"Error running graph: {e}")
        raise HTTPException(status_code=500, detail=f"Graph execution failed: {str(e)}")


@app.get("/graph/state/{run_id}", response_model=RunStateResponse)
def get_run_state(run_id: UUID) -> RunStateResponse:
    """
    Get the current state and execution log for a workflow run.
    
    Args:
        run_id: The unique identifier for the run
        
    Returns:
        RunStateResponse with final state, log, and finished status
        
    Raises:
        HTTPException: If run not found
    """
    result = storage.get_run(run_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Run with id {run_id} not found")
    
    return RunStateResponse(
        run_id=run_id,
        final_state=result.final_state,
        log=result.log,
        finished=True  # Currently all runs are synchronous
    )

