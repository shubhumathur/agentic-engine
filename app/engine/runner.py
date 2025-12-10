"""Core graph execution engine."""

import logging
from copy import deepcopy
from datetime import datetime, timezone
from typing import Dict
from uuid import UUID, uuid4

from app.engine.registry import ToolRegistry
from app.models import EdgeDefinition, GraphCreateRequest, RunLogEntry, RunResult

logger = logging.getLogger(__name__)


class GraphRunner:
    """Executes workflow graphs by running nodes sequentially."""
    
    def __init__(self, registry: ToolRegistry) -> None:
        """
        Initialize the graph runner with a tool registry.
        
        Args:
            registry: The tool registry to use for looking up node tools
        """
        self.registry = registry
    
    def _choose_next_node(
        self, 
        current: str, 
        edges: list[EdgeDefinition], 
        state: dict
    ) -> str | None:
        """
        Determine the next node to execute based on current node and edges.
        
        Handles conditional branching: if an edge has a condition_key, it's only
        taken if state[condition_key] == condition_value. Unconditional edges
        are taken if no conditional edges match.
        
        Args:
            current: The name of the current node
            edges: List of all edge definitions in the graph
            state: The current shared state
            
        Returns:
            The name of the next node to execute, or None if no valid edge found
        """
        # Filter edges that start from the current node
        outgoing_edges = [e for e in edges if e.source == current]
        
        if not outgoing_edges:
            return None  # No outgoing edges, end of graph
        
        # Check conditional edges first
        conditional_edges = [e for e in outgoing_edges if e.condition_key is not None]
        for edge in conditional_edges:
            state_value = state.get(edge.condition_key)
            if state_value == edge.condition_value:
                return edge.target
        
        # If no conditional edges matched, check for unconditional edges
        unconditional_edges = [e for e in outgoing_edges if e.condition_key is None]
        if unconditional_edges:
            return unconditional_edges[0].target
        
        # No valid edge found
        return None
    
    def run(
        self, 
        graph: GraphCreateRequest, 
        initial_state: dict, 
        max_steps: int = 100
    ) -> RunResult:
        """
        Execute a workflow graph with the given initial state.
        
        The runner executes nodes sequentially, updating the shared state after
        each node. It supports branching (via conditional edges) and looping
        (via edges that point back to earlier nodes).
        
        Args:
            graph: The graph definition to execute
            initial_state: The initial state dictionary
            max_steps: Maximum number of steps to prevent infinite loops
            
        Returns:
            RunResult containing the final state and execution log
            
        Raises:
            KeyError: If a node references a tool that doesn't exist
            ValueError: If start_node is not found in the graph
        """
        # Deep copy initial state to avoid mutating the input
        state = deepcopy(initial_state)
        
        # Generate a unique run ID
        run_id = uuid4()
        
        # Build a mapping from node name to tool name for fast lookup
        node_map: Dict[str, str] = {n.name: n.tool_name for n in graph.nodes}
        
        # Validate start node exists
        if graph.start_node not in node_map:
            raise ValueError(f"Start node '{graph.start_node}' not found in graph nodes")
        
        # Initialize execution state
        current = graph.start_node
        log: list[RunLogEntry] = []
        steps = 0
        
        logger.info(f"Starting graph execution with run_id={run_id}, start_node={current}")
        
        # Main execution loop
        while current is not None and steps < max_steps:
            steps += 1
            
            # Get the tool name for the current node
            if current not in node_map:
                raise KeyError(f"Node '{current}' not found in node_map")
            
            tool_name = node_map[current]
            
            # Get the tool function from registry
            try:
                tool = self.registry.get(tool_name)
            except KeyError as e:
                logger.error(f"Tool '{tool_name}' not found for node '{current}'")
                raise
            
            # Execute the tool
            logger.info(f"Executing node '{current}' with tool '{tool_name}' (step {steps})")
            try:
                updates = tool(state)
            except Exception as e:
                logger.error(f"Error executing tool '{tool_name}' in node '{current}': {e}")
                raise RuntimeError(f"Tool '{tool_name}' failed: {e}") from e
            
            # Update state with tool results
            if updates is not None:
                if isinstance(updates, dict):
                    state.update(updates)
                else:
                    logger.warning(f"Tool '{tool_name}' returned non-dict value: {updates}")
            
            # Log this step
            log_entry = RunLogEntry(
                node=current,
                state_snapshot=deepcopy(state),
                timestamp=datetime.now(timezone.utc)
            )
            log.append(log_entry)
            
            # Determine next node
            next_node = self._choose_next_node(current, graph.edges, state)
            current = next_node
            
            if current is None:
                logger.info(f"Graph execution completed after {steps} steps")
        
        if steps >= max_steps:
            logger.warning(f"Graph execution stopped after reaching max_steps={max_steps}")
        
        return RunResult(
            run_id=run_id,
            final_state=state,
            log=log
        )

