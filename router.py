from packet import Packet


class Router:
    def __init__(self, label):
        self.label = label
        self.routing_table = {}

    def set_routing_table(self, table):
        self.routing_table = table

    def get_next_hop(self, destination):
        entry = self.routing_table.get(destination)
        return entry['next_hop'] if entry else None

    def receive_packet(self, packet, network, routers):
        prev = packet.path[-1] if packet.path else None
        packet.path.append(self.label)
        if prev is not None:
            packet.accumulated_cost += network.get_cost(prev, self.label)
            packet.hop_count += 1

        if self.label == packet.destination:
            path_str = ' → '.join(packet.path)
            cost = packet.accumulated_cost
            cost_str = str(int(cost)) if cost == int(cost) else str(cost)
            print(f"Forwarding Path for Packet.{packet.id}: {path_str}\n")
            print(f"Hop Count: {packet.hop_count}\n")
            print(f"Total Cost: {cost_str}")
            return

        next_hop = self.get_next_hop(packet.destination)
        if next_hop is None:
            return
        routers[next_hop].receive_packet(packet, network, routers)

    def print_routing_table(self):
        print(f"Routing Table for {self.label}:")
        print(f"{'Destination':<15}{'Next Hop':<12}{'Cost'}")
        print(f"{'-----------':<15}{'--------':<12}{'----'}")
        for dest in sorted(self.routing_table.keys()):
            entry = self.routing_table[dest]
            cost = entry['cost']
            cost_str = str(int(cost)) if cost == int(cost) else str(cost)
            print(f"{dest:<15}{entry['next_hop']:<12}{cost_str}")
