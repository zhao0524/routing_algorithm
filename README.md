# CP372 Assignment 3 — Routing Algorithms Simulation

A Python simulation framework for computing shortest paths in computer networks using Dijkstra's algorithm and Bellman-Ford algorithm. Demonstrates routing table construction, packet forwarding via hop-by-hop routing, and network topology change detection.

## Requirements

- **Python 3.6+** (no version-specific features)
- **matplotlib** (for Part E performance charts): `pip install matplotlib`

## Files

- **`packet.py`** — Packet class with path tracking, hop count, and accumulated cost
- **`network.py`** — Network graph class with adjacency list, link management, and connectivity checks
- **`dijkstra.py`** — Dijkstra's shortest path algorithm with routing table construction and performance stats
- **`bellman_ford.py`** — Bellman-Ford algorithm (alternative to Dijkstra, handles negative weights)
- **`router.py`** — Router class with routing table lookup and hop-by-hop packet forwarding
- **`simulation.py`** — Network topology change simulation (link failures, additions, cost changes, router failures)
- **`performance.py`** — Performance analysis framework with benchmark plots
- **`main.py`** — Command-line interface for all operations
- **`topology.csv`** — Default 12-router network topology in edge-list CSV format

## Usage

### Show Network Topology (Adjacency Matrix)

```bash
python main.py show-topology
```

### Show Routing Table for a Specific Router

```bash
python main.py route-table R1
```

### Show All Routing Tables

```bash
python main.py all-tables
```

### Simulate Packet Forwarding (Hop-by-Hop)

```bash
python main.py forward R1 R12
```

### Simulate a Random Topology Change

```bash
python main.py simulate-change R1 R12
```

Randomly applies one of four change types: link failure, link addition, cost change, or router failure. Compares shortest path before and after the change.

### Run Performance Analysis

```bash
python main.py performance
```

Benchmarks routing table computation for networks of size 10, 20, 50, and 100 routers. Opens an interactive chart window showing:
- Average path cost vs. network size
- Average hop count vs. network size
- Total routing table entries vs. network size
- Computation time vs. network size

Save chart to file:

```bash
python main.py performance --save chart.png
```

Custom network sizes:

```bash
python main.py performance --sizes 5 15 25
```

### Use a Custom Topology File

```bash
python main.py --topology my_topology.csv forward R1 R5
python main.py --topology my_topology.csv show-topology
python main.py --topology my_topology.csv all-tables
```

## Topology File Format

The topology file is a CSV with three columns: `source`, `destination`, `cost`.

Each row represents an undirected edge between two routers with a numeric cost (distance, delay, etc.).

Example (3-router network):

```csv
source,destination,cost
R1,R2,10
R1,R3,5
R2,R3,7
```

This defines:
- Link R1↔R2 with cost 10
- Link R1↔R3 with cost 5
- Link R2↔R3 with cost 7

## Sample Output

### `forward` Command

```
Forwarding Path for Packet.1: R1 → R4 → R8 → R9 → R10 → R12

Hop Count: 5

Total Cost: 30
```

The packet travels R1 → R4 → R8 → R9 → R10 → R12, taking 5 hops with a total path cost of 30.
