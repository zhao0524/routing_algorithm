import random
from network import NetworkError
import dijkstra

CHANGE_TYPES = ['link_failure', 'link_add', 'cost_change', 'router_failure']


def _all_links(network):
    seen = set()
    links = []
    for r1 in network.get_routers():
        for r2 in network.get_neighbors(r1):
            key = tuple(sorted([r1, r2]))
            if key not in seen:
                seen.add(key)
                links.append((r1, r2, network.get_cost(r1, r2)))
    return links


def _do_cost_change(network):
    links = _all_links(network)
    random.shuffle(links)
    r1, r2, old_cost = links[0]
    candidates = [c for c in range(1, 21) if c != old_cost]
    new_cost = random.choice(candidates)
    network.change_cost(r1, r2, new_cost)
    return {
        'type': 'cost_change',
        'description': f"Cost of link {r1}-{r2} changed from {old_cost} to {new_cost}",
        'details': {'router1': r1, 'router2': r2, 'old_cost': old_cost, 'new_cost': new_cost},
    }


def _do_link_failure(network):
    links = _all_links(network)
    random.shuffle(links)
    for r1, r2, cost in links[:10]:
        network.remove_link(r1, r2)
        if network.is_connected():
            return {
                'type': 'link_failure',
                'description': f"Link {r1}-{r2} removed (was cost {cost})",
                'details': {'router1': r1, 'router2': r2, 'old_cost': cost},
            }
        network.add_link(r1, r2, cost)
    return _do_cost_change(network)


def simulate_random_change(network):
    change_type = random.choice(CHANGE_TYPES)

    if change_type == 'link_failure':
        return _do_link_failure(network)

    elif change_type == 'link_add':
        routers = network.get_routers()
        pairs = [
            (r1, r2)
            for i, r1 in enumerate(routers)
            for r2 in routers[i + 1:]
            if network.get_cost(r1, r2) == float('inf')
        ]
        if not pairs:
            return _do_cost_change(network)
        r1, r2 = random.choice(pairs)
        new_cost = random.randint(1, 20)
        network.add_link(r1, r2, new_cost)
        return {
            'type': 'link_add',
            'description': f"Link {r1}-{r2} added with cost {new_cost}",
            'details': {'router1': r1, 'router2': r2, 'new_cost': new_cost},
        }

    elif change_type == 'cost_change':
        return _do_cost_change(network)

    else:  # router_failure
        routers = network.get_routers()
        candidates = routers[:]
        random.shuffle(candidates)
        for label in candidates[:10]:
            neighbors = network.get_neighbors(label)
            removed_links = [(label, nb, network.get_cost(label, nb)) for nb in neighbors]
            network.remove_router(label)
            if network.is_connected():
                return {
                    'type': 'router_failure',
                    'description': f"Router {label} removed with {len(removed_links)} link(s)",
                    'details': {'router': label, 'removed_links': removed_links},
                }
            network.add_router(label)
            for r1, r2, cost in removed_links:
                network.add_link(r1, r2, cost)
        return _do_link_failure(network)


def run_with_change(network, src, dst):
    results = dijkstra.compute(network, src)
    if dst in results:
        before_cost, before_path = results[dst]
    else:
        before_cost, before_path = float('inf'), None

    change = simulate_random_change(network)

    routers = network.get_routers()
    if src not in routers or dst not in routers:
        after_path = None
        after_cost = float('inf')
    else:
        results_after = dijkstra.compute(network, src)
        if dst in results_after:
            after_cost, after_path = results_after[dst]
        else:
            after_path = None
            after_cost = float('inf')

    return {
        'before': {'path': before_path, 'cost': before_cost},
        'change': change,
        'after': {'path': after_path, 'cost': after_cost},
    }
