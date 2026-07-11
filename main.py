import argparse
import io
import os
import sys

from network import Network
from dijkstra import build_all_routing_tables
from router import Router
from packet import Packet


def _build_routers(network, routing_tables):
    routers = {label: Router(label) for label in network.get_routers()}
    for label, table in routing_tables.items():
        routers[label].set_routing_table(table)
    return routers


def cmd_show_topology(network):
    labels = sorted(network.get_routers())
    matrix = network.to_adjacency_matrix()
    col_w = max(len(l) for l in labels) + 2
    header = f"{'':>{col_w}}" + "".join(f"{l:>{col_w}}" for l in labels)
    print(header)
    for r1 in labels:
        row = f"{r1:>{col_w}}"
        for r2 in labels:
            cost = matrix[r1][r2]
            val = "inf" if cost == float('inf') else str(int(cost) if cost == int(cost) else cost)
            row += f"{val:>{col_w}}"
        print(row)


def cmd_route_table(network, label):
    tables, _ = build_all_routing_tables(network)
    routers = _build_routers(network, tables)
    if label not in routers:
        print(f"Router {label} not found in topology.")
        sys.exit(1)
    routers[label].print_routing_table()


def cmd_all_tables(network):
    tables, _ = build_all_routing_tables(network)
    routers = _build_routers(network, tables)
    for label in sorted(routers.keys()):
        routers[label].print_routing_table()
        print()


def cmd_forward(network, source, destination):
    tables, _ = build_all_routing_tables(network)
    routers = _build_routers(network, tables)
    if source not in routers:
        print(f"Router {source} not found in topology.")
        sys.exit(1)
    if destination not in routers:
        print(f"Router {destination} not found in topology.")
        sys.exit(1)
    packet = Packet(1, source, destination)
    routers[source].receive_packet(packet, network, routers)


def cmd_simulate_change(network, source, destination):
    try:
        import simulation
    except ImportError:
        print("not yet implemented")
        return

    result = simulation.run_with_change(network, source, destination)

    before = result['before']
    change = result['change']
    after = result['after']

    def fmt_path(path):
        return " -> ".join(path) if path else "N/A"

    def fmt_cost(cost):
        return str(int(cost) if cost != float('inf') and cost == int(cost) else cost)

    print(f"Topology Change Simulation: {source} -> {destination}")
    print()
    print("Before:")
    print(f"  Path: {fmt_path(before['path'])}")
    print(f"  Cost: {fmt_cost(before['cost'])}")
    print()
    print(f"Change: [{change['type']}] {change['description']}")
    print()
    print("After:")
    if after['path'] is None:
        print("  No path available")
    else:
        print(f"  Path: {fmt_path(after['path'])}")
        print(f"  Cost: {fmt_cost(after['cost'])}")


def cmd_performance(sizes, save):
    try:
        import performance
        results = performance.run_analysis(sizes=sizes)
        performance.print_table(results)
        if save:
            performance.plot_charts(results, save_path=save)
        else:
            performance.plot_charts(results)
    except ImportError:
        print("not yet implemented")


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    default_topology = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'topology.csv')

    parser = argparse.ArgumentParser(description='CP372 Assignment 3 — Network Routing CLI')
    parser.add_argument('--topology', default=default_topology, metavar='FILE',
                        help='Path to topology CSV (default: topology.csv)')
    subparsers = parser.add_subparsers(dest='command', required=True)

    subparsers.add_parser('show-topology', help='Print adjacency matrix')

    p_rt = subparsers.add_parser('route-table', help='Print routing table for a router')
    p_rt.add_argument('router', help='Router label (e.g. R1)')

    subparsers.add_parser('all-tables', help='Print routing tables for all routers')

    p_fwd = subparsers.add_parser('forward', help='Forward a packet hop-by-hop')
    p_fwd.add_argument('source', help='Source router label')
    p_fwd.add_argument('destination', help='Destination router label')

    p_sim = subparsers.add_parser('simulate-change', help='Simulate a topology change')
    p_sim.add_argument('source', help='Source router label')
    p_sim.add_argument('destination', help='Destination router label')

    p_perf = subparsers.add_parser('performance', help='Run performance analysis')
    p_perf.add_argument('--sizes', nargs='+', type=int, default=[10, 20, 50, 100],
                        metavar='N', help='Network sizes to benchmark')
    p_perf.add_argument('--save', metavar='FILE', help='Save chart to file')

    args = parser.parse_args()

    if args.command != 'performance':
        network = Network()
        network.load_from_csv(args.topology)

    if args.command == 'show-topology':
        cmd_show_topology(network)
    elif args.command == 'route-table':
        cmd_route_table(network, args.router)
    elif args.command == 'all-tables':
        cmd_all_tables(network)
    elif args.command == 'forward':
        cmd_forward(network, args.source, args.destination)
    elif args.command == 'simulate-change':
        cmd_simulate_change(network, args.source, args.destination)
    elif args.command == 'performance':
        cmd_performance(args.sizes, args.save)


if __name__ == '__main__':
    main()
