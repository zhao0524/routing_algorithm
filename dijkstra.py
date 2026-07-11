import heapq
import time
import tracemalloc


def compute(network, source):
    routers = network.get_routers()
    dist = {r: float('inf') for r in routers}
    dist[source] = 0.0
    prev = {r: None for r in routers}
    heap = [(0.0, source)]
    visited = set()

    while heap:
        cost, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)
        for v in network.get_neighbors(u):
            new_cost = cost + network.get_cost(u, v)
            if new_cost < dist[v]:
                dist[v] = new_cost
                prev[v] = u
                heapq.heappush(heap, (new_cost, v))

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
    return {'time_ms': elapsed, 'memory_bytes': peak, 'algorithm': 'dijkstra'}
