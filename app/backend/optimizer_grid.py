import networkx as nx
import matplotlib.pyplot as plt
import random

# --- Grid setup ---
def create_sample_grid(num_nodes=6):
    G = nx.Graph()
    for i in range(num_nodes):
        demand = random.randint(50, 150)
        supply = random.randint(50, 150)
        G.add_node(i, demand=demand, supply=supply, net_load=demand - supply)
    for i in range(num_nodes - 1):
        G.add_edge(i, i+1, capacity=random.randint(100, 200), flow=0)
    return G

def simulate_power_flow(G):
    for u, v in G.edges():
        G[u][v]['flow'] = 0
    generators = [n for n, d in G.nodes(data=True) if d['net_load'] < 0]
    consumers = [n for n, d in G.nodes(data=True) if d['net_load'] > 0]
    for consumer in consumers:
        demand = G.nodes[consumer]['net_load']
        for generator in generators:
            supply = -G.nodes[generator]['net_load']
            if supply <= 0:
                continue
            transfer = min(demand, supply)
            try:
                path = nx.shortest_path(G, generator, consumer)
            except nx.NetworkXNoPath:
                continue
            for i in range(len(path) - 1):
                u, v = path[i], path[i+1]
                G[u][v]['flow'] += transfer
            G.nodes[generator]['net_load'] += transfer
            G.nodes[consumer]['net_load'] -= transfer
            demand -= transfer
            if demand <= 0:
                break
    return G

def detect_congestion(G):
    congested_edges = []
    for u, v, d in G.edges(data=True):
        if d['flow'] > d['capacity']:
            congested_edges.append((u, v))
    return congested_edges

# --- Load Balancer / Optimizer ---
def balance_loads(G):
    congested_edges = detect_congestion(G)
    if not congested_edges:
        return

    for u, v in congested_edges:
        # Step 1: Reduce demand at consumer nodes
        for node in (u, v):
            if G.nodes[node]['net_load'] > 0:  # consumer
                old_demand = G.nodes[node]['demand']
                new_demand = int(old_demand * 0.8)  # cut 20%
                G.nodes[node]['demand'] = new_demand
                G.nodes[node]['net_load'] = new_demand - G.nodes[node]['supply']

        # Step 2: Increase nearby generator supply
        for node in (u, v):
            if G.nodes[node]['net_load'] < 0:  # generator
                old_supply = G.nodes[node]['supply']
                new_supply = int(old_supply * 1.2)  # boost 20%
                G.nodes[node]['supply'] = new_supply
                G.nodes[node]['net_load'] = G.nodes[node]['demand'] - new_supply

    # Re-run flow after adjustments
    simulate_power_flow(G)

# --- Visualization ---
def visualize_grid(G, pos, ax):
    ax.clear()
    node_colors = []
    for n, d in G.nodes(data=True):
        if d['net_load'] < 0:
            node_colors.append("green")  # generator
        elif d['net_load'] > 0:
            node_colors.append("red")    # consumer
        else:
            node_colors.append("gray")
    congested = detect_congestion(G)
    edge_colors = []
    for u, v in G.edges():
        if (u, v) in congested or (v, u) in congested:
            edge_colors.append("red")
        else:
            edge_colors.append("black")
    nx.draw(G, pos, with_labels=True, node_color=node_colors,
            edge_color=edge_colors, node_size=600, font_size=9, width=2, ax=ax)
    edge_labels = {(u, v): f"{d['flow']}/{d['capacity']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7, ax=ax)
    ax.set_title("Grid Optimization - Auto Congestion Relief")

# --- Demo run ---
def run_optimizer_demo():
    G = create_sample_grid()
    pos = nx.spring_layout(G, seed=42)

    # Step 1: Initial flow
    simulate_power_flow(G)

    # Step 2: Try balancing
    balance_loads(G)

    # Step 3: Show result
    fig, ax = plt.subplots(figsize=(7,5))
    visualize_grid(G, pos, ax)
    plt.show()

if __name__ == "__main__":
    run_optimizer_demo()
