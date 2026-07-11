import dijkstra
from network import Network


def run_analysis(sizes=None):
    if sizes is None:
        sizes = [10, 20, 50, 100]

    results = []
    for n in sizes:
        net = Network()
        random_net = net.generate_random(n)
        routing_tables, time_ms = dijkstra.build_all_routing_tables(random_net)

        routers = random_net.get_routers()
        all_costs = []
        all_hops = []
        total_entries = 0

        for src in routers:
            table = routing_tables[src]
            total_entries += len(table)
            for dst, info in table.items():
                if dst == src:
                    continue
                all_costs.append(info['cost'])
                path_len = _path_length(routing_tables, src, dst)
                if path_len is not None:
                    all_hops.append(path_len - 1)

        avg_path_cost = sum(all_costs) / len(all_costs) if all_costs else 0.0
        avg_hop_count = sum(all_hops) / len(all_hops) if all_hops else 0.0

        results.append({
            'size': n,
            'avg_path_cost': avg_path_cost,
            'avg_hop_count': avg_hop_count,
            'total_table_entries': total_entries,
            'computation_time_ms': time_ms,
        })

    return results


def _path_length(routing_tables, src, dst):
    hops = 0
    current = src
    visited = set()
    while current != dst:
        if current in visited or current not in routing_tables:
            return None
        visited.add(current)
        table = routing_tables[current]
        if dst not in table:
            return None
        next_hop = table[dst]['next_hop']
        if next_hop == current:
            return None
        current = next_hop
        hops += 1
        if hops > len(routing_tables) + 1:
            return None
    return hops


def print_table(results):
    print()
    print("Performance Analysis Results")
    print("=" * 60)
    print(f"{'Network Size':<14}{'Avg Path Cost':>15}{'Avg Hop Count':>15}{'Table Entries':>15}{'Time (ms)':>11}")
    print(f"{'-'*12:<14}{'-'*13:>15}{'-'*13:>15}{'-'*13:>15}{'-'*9:>11}")
    for r in results:
        label = f"{r['size']} Routers"
        print(
            f"{label:<14}"
            f"{r['avg_path_cost']:>15.2f}"
            f"{r['avg_hop_count']:>15.2f}"
            f"{r['total_table_entries']:>15}"
            f"{r['computation_time_ms']:>11.2f}"
        )
    print("=" * 60)


def plot_charts(results, save_path=None):
    import matplotlib.pyplot as plt

    sizes = [r['size'] for r in results]
    avg_costs = [r['avg_path_cost'] for r in results]
    avg_hops = [r['avg_hop_count'] for r in results]
    entries = [r['total_table_entries'] for r in results]
    times = [r['computation_time_ms'] for r in results]

    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    fig.suptitle('CP372 Assignment 3 — Performance Analysis')

    axes[0, 0].plot(sizes, avg_costs, marker='o')
    axes[0, 0].set_title('Network Size vs Avg Path Cost')
    axes[0, 0].set_xlabel('Network Size (routers)')
    axes[0, 0].set_ylabel('Avg Path Cost')

    axes[0, 1].plot(sizes, avg_hops, marker='o', color='orange')
    axes[0, 1].set_title('Network Size vs Avg Hop Count')
    axes[0, 1].set_xlabel('Network Size (routers)')
    axes[0, 1].set_ylabel('Avg Hop Count')

    axes[1, 0].plot(sizes, entries, marker='o', color='green')
    axes[1, 0].set_title('Network Size vs Total Table Entries')
    axes[1, 0].set_xlabel('Network Size (routers)')
    axes[1, 0].set_ylabel('Total Table Entries')

    axes[1, 1].plot(sizes, times, marker='o', color='red')
    axes[1, 1].set_title('Network Size vs Computation Time (ms)')
    axes[1, 1].set_xlabel('Network Size (routers)')
    axes[1, 1].set_ylabel('Time (ms)')

    plt.tight_layout()

    if save_path is None:
        plt.show()
    else:
        plt.savefig(save_path)
        plt.close()
