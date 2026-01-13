#!/usr/bin/env python3
"""
Find the longest routing cycle in a claim routing file.

Input format: <source_system>|<destination_system>|<claim_id>|<status_code>
Output: <claim_id>,<status_code>,<cycle_length>
"""

import sys
from collections import defaultdict
from typing import Dict, Set, List, Tuple, Optional


def parse_line(line: str) -> Optional[Tuple[str, str, str, str]]:
    """Parse a line and return (source, dest, claim_id, status_code) or None if invalid."""
    line = line.strip()
    if not line:
        return None
    parts = line.split('|')
    if len(parts) != 4:
        return None
    return tuple(parts)


def build_graph(edges: List[Tuple[str, str]]) -> Dict[str, Set[str]]:
    """Build a directed graph from a list of edges."""
    graph = defaultdict(set)
    for source, dest in edges:
        graph[source].add(dest)
    return graph


def find_longest_cycle_in_graph(graph: Dict[str, Set[str]]) -> int:
    """Find the length of the longest simple cycle in the graph."""
    if not graph:
        return 0
    
    max_cycle_length = 0  # Local variable that can be modified by nested function via nonlocal
    
    def find_cycles_dfs(
        start_node: str,
        current_node: str,
        path: List[str],
        node_to_index: Dict[str, int]
    ) -> None:
        """
        Find the longest simple cycle starting from start_node using DFS.
        Updates max_cycle_length in the enclosing scope if a longer cycle is found.
        """
        nonlocal max_cycle_length
        
        # If we've returned to the start node, we found a cycle
        if current_node == start_node:
            if len(path) == 0:
                # Self-loop: A->A, length is 1
                cycle_length = 1
            else:
                # Regular cycle: path has nodes, +1 for the edge back to start
                # Example: A->B->C->A with path=[B,C] gives length 3
                cycle_length = len(path) + 1
            if cycle_length > max_cycle_length:
                max_cycle_length = cycle_length
            return
        
        # If current node is already in path, we found a cycle (but not necessarily starting from start_node)
        if current_node in node_to_index:
            # Find the cycle: from first occurrence of current_node to end, plus current_node
            # The cycle is: path[cycle_start_idx] -> ... -> path[-1] -> current_node
            # Number of edges = number of nodes in cycle - 1
            cycle_start_idx = node_to_index[current_node]  # O(1) lookup instead of O(n)
            # Cycle nodes: path[cycle_start_idx:] + [current_node]
            # Number of nodes = len(path) - cycle_start_idx + 1
            # Number of edges = number of nodes - 1 = len(path) - cycle_start_idx
            cycle_length = len(path) - cycle_start_idx
            if cycle_length > max_cycle_length:
                max_cycle_length = cycle_length
            return
        
        # Add current node to path
        path.append(current_node)
        node_to_index[current_node] = len(path) - 1  # Store index for O(1) lookup
        
        # Explore neighbors (only if node exists in graph to avoid creating empty sets)
        if current_node in graph:
            for neighbor in graph[current_node]:
                find_cycles_dfs(start_node, neighbor, path, node_to_index)
        
        # Backtrack
        path.pop()
        del node_to_index[current_node]
    
    # Build set of all nodes (sources and destinations)
    all_nodes = set(graph.keys())
    all_nodes.update(node for dest_set in graph.values() for node in dest_set)
    
    # Track which nodes have been fully explored to avoid redundant work
    # A node is "fully explored" if we've started DFS from it
    explored_nodes = set()
    
    # Try starting from each node that has outgoing edges
    for start_node in all_nodes:
        if start_node in graph and graph[start_node] and start_node not in explored_nodes:
            path = []
            node_to_index = {}  # Map node to its index in path for O(1) lookup
            for neighbor in graph[start_node]:
                find_cycles_dfs(start_node, neighbor, path, node_to_index)
            explored_nodes.add(start_node)
    
    return max_cycle_length


def process_file(input_file: str) -> None:
    """
    Process the input file and find the longest cycle.
    Streams through the file to avoid loading everything into memory.
    """
    # Group edges by (claim_id, status_code)
    edges_by_key = defaultdict(list)
    
    # First pass: collect all edges grouped by (claim_id, status_code)
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            for line in f:
                parsed_line = parse_line(line)
                if parsed_line is None:
                    continue
                
                source, dest, claim_id, status_code = parsed_line
                key = (claim_id, status_code)
                edges_by_key[key].append((source, dest))
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Process each (claim_id, status_code) group
    max_cycle_length = 0
    best_claim_id = None
    best_status_code = None
    
    for (claim_id, status_code), edges in edges_by_key.items():
        # Skip graphs that can't have cycles (need at least 2 edges for a 2-node cycle)
        if len(edges) < 2:
            continue
        
        # Build graph for this (claim_id, status_code)
        graph = build_graph(edges)
        
        # Find longest cycle in this graph
        cycle_length = find_longest_cycle_in_graph(graph)
        
        if cycle_length > max_cycle_length:
            max_cycle_length = cycle_length
            best_claim_id = claim_id
            best_status_code = status_code
    
    # Output result to file
    output_file = "cycles_found.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        if best_claim_id is not None:
            f.write(f"{best_claim_id},{best_status_code},{max_cycle_length}\n")
        else:
            # No cycles found
            f.write(",,0\n")


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python find_cycle.py <input_file>", file=sys.stderr)
        sys.exit(1)
    
    input_file = sys.argv[1]
    process_file(input_file)
