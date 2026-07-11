import csv
import random
from collections import deque


class NetworkError(Exception):
    pass


class Network:
    def __init__(self):
        self.adj = {}

    def load_from_csv(self, filepath):
        with open(filepath, newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                src = row['source'].strip()
                dst = row['destination'].strip()
                cost = float(row['cost'].strip())
                self.add_link(src, dst, cost)

    def get_routers(self):
        return sorted(self.adj.keys())

    def get_cost(self, r1, r2):
        return self.adj.get(r1, {}).get(r2, float('inf'))

    def get_neighbors(self, r):
        return list(self.adj.get(r, {}).keys())

    def add_link(self, r1, r2, cost):
        self.add_router(r1)
        self.add_router(r2)
        self.adj[r1][r2] = cost
        self.adj[r2][r1] = cost

    def remove_link(self, r1, r2):
        if r2 not in self.adj.get(r1, {}):
            raise NetworkError(f"Link {r1}-{r2} does not exist")
        del self.adj[r1][r2]
        del self.adj[r2][r1]

    def change_cost(self, r1, r2, new_cost):
        if r2 not in self.adj.get(r1, {}):
            raise NetworkError(f"Link {r1}-{r2} does not exist")
        self.adj[r1][r2] = new_cost
        self.adj[r2][r1] = new_cost

    def add_router(self, label):
        if label not in self.adj:
            self.adj[label] = {}

    def remove_router(self, label):
        if label not in self.adj:
            raise NetworkError(f"Router {label} does not exist")
        for neighbor in list(self.adj[label].keys()):
            del self.adj[neighbor][label]
        del self.adj[label]

    def to_adjacency_matrix(self):
        routers = self.get_routers()
        matrix = {}
        for r1 in routers:
            matrix[r1] = {}
            for r2 in routers:
                matrix[r1][r2] = self.get_cost(r1, r2)
        return matrix

    def generate_random(self, n):
        labels = [f'R{i}' for i in range(1, n + 1)]
        net = Network()
        for label in labels:
            net.add_router(label)

        shuffled = labels[:]
        random.shuffle(shuffled)
        connected = [shuffled[0]]
        for i in range(1, n):
            src = shuffled[i]
            dst = random.choice(connected)
            net.add_link(src, dst, random.randint(1, 20))
            connected.append(src)

        max_edges = n * (n - 1) // 2
        target = int(n * 1.5)
        current_edges = n - 1
        attempts = 0
        while current_edges < target and current_edges < max_edges and attempts < max_edges * 4:
            attempts += 1
            r1, r2 = random.sample(labels, 2)
            if r2 not in net.adj[r1]:
                net.add_link(r1, r2, random.randint(1, 20))
                current_edges += 1

        assert net.is_connected()
        return net

    def is_connected(self):
        routers = self.get_routers()
        if not routers:
            return True
        visited = set()
        queue = deque([routers[0]])
        visited.add(routers[0])
        while queue:
            current = queue.popleft()
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return len(visited) == len(routers)


if __name__ == '__main__':
    from packet import Packet

    net = Network()
    net.add_link('R1', 'R2', 12.0)
    net.add_link('R1', 'R3', 3.0)
    net.add_link('R2', 'R3', 5.0)
    net.add_link('R3', 'R4', 7.0)

    assert net.get_cost('R1', 'R2') == 12.0, "get_cost R1->R2"
    assert net.get_cost('R2', 'R1') == 12.0, "get_cost R2->R1 (undirected)"
    assert net.get_cost('R1', 'R4') == float('inf'), "get_cost no direct link"
    assert sorted(net.get_neighbors('R1')) == ['R2', 'R3'], "get_neighbors R1"
    assert net.get_routers() == ['R1', 'R2', 'R3', 'R4'], "get_routers sorted"
    assert net.is_connected() is True, "connected graph"

    net.remove_link('R2', 'R3')
    assert net.get_cost('R2', 'R3') == float('inf'), "link removed"
    assert net.is_connected() is True, "still connected after remove"

    net2 = Network()
    net2.add_link('A', 'B', 1.0)
    net2.add_router('C')
    assert net2.is_connected() is False, "disconnected: isolated router"

    try:
        net.remove_link('R1', 'R99')
        assert False, "should have raised NetworkError"
    except NetworkError:
        pass

    net.change_cost('R1', 'R2', 99.0)
    assert net.get_cost('R1', 'R2') == 99.0, "change_cost"
    assert net.get_cost('R2', 'R1') == 99.0, "change_cost bidirectional"

    net.remove_router('R4')
    assert 'R4' not in net.get_routers(), "router removed"
    assert net.get_cost('R3', 'R4') == float('inf'), "links to removed router gone"

    try:
        net.remove_router('R99')
        assert False, "should have raised NetworkError"
    except NetworkError:
        pass

    matrix = net.to_adjacency_matrix()
    assert matrix['R1']['R2'] == 99.0
    assert matrix['R1']['R3'] == 3.0
    assert matrix['R1']['R1'] == float('inf'), "no self-loop"

    pkt = Packet('p1', 'R1', 'R4')
    assert pkt.id == 'p1'
    assert pkt.source == 'R1'
    assert pkt.destination == 'R4'
    assert pkt.path == []
    assert pkt.hop_count == 0
    assert pkt.accumulated_cost == 0.0

    print("All tests passed.")
