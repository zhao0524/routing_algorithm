import time
import tracemalloc


def compute(network, source):
    routers = network.get_routers()
    n = len(routers)
    dist = {r: float('inf') for r in routers}
    dist[source] = 0.0
    prev = {r: None for r in routers}

    edges = []
    for u in routers:
        for v in network.get_neighbors(u):
            edges.append((u, v, network.get_cost(u, v)))

    for _ in range(n - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] != float('inf') and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                prev[v] = u
                updated = True
        if not updated:
            break

    for u, v, w in edges:
        if dist[u] != float('inf') and dist[u] + w < dist[v]:
            print(f"Warning: negative cycle detected involving edge {u}-{v}")
            break

    result = {}
    for dest in routers:
        if dist[dest] == float('inf'):
            continue
        path = []
        node = dest
        while node is not None:
            path.append(node)
            node = prev[node]
        path.reverse()
        result[dest] = (dist[dest], path)
    return result


def build_all_routing_tables(network):
    routers = network.get_routers()
    routing_tables = {}
    start = time.perf_counter()
    for src in routers:
        paths = compute(network, src)
        table = {}
        for dest, (cost, path) in paths.items():
            next_hop = path[1] if len(path) > 1 else src
            table[dest] = {'next_hop': next_hop, 'cost': cost}
        routing_tables[src] = table
    elapsed = (time.perf_counter() - start) * 1000
    return routing_tables, elapsed


def get_comparison_stats(network):
    tracemalloc.start()
    start = time.perf_counter()
    for src in network.get_routers():
        compute(network, src)
    elapsed = (time.perf_counter() - start) * 1000
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {'time_ms': elapsed, 'memory_bytes': peak, 'algorithm': 'bellman_ford'}
