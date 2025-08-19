import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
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

# --- Visualization ---
def visualize_grid(G, congested_edges, pos, ax, timestep):
    ax.clear()
    node_colors = []
    for n, d in G.nodes(data=True):
        if d['net_load'] < 0:
            node_colors.append("green")  # generator
        elif d['net_load'] > 0:
            node_colors.append("red")    # consumer
        else:
            node_colors.append("gray")
    edge_colors = []
    for u, v in G.edges():
        if (u, v) in congested_edges or (v, u) in congested_edges:
            edge_colors.append("red")
        else:
            edge_colors.append("black")
    nx.draw(G, pos, with_labels=True, node_color=node_colors,
            edge_color=edge_colors, node_size=600, font_size=9, width=2, ax=ax)
    edge_labels = {(u, v): f"{d['flow']}/{d['capacity']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7, ax=ax)
    ax.set_title(f"Grid Simulation - Hour {timestep}")

# --- Time Series Simulation ---
def run_time_series_simulation():
    G = create_sample_grid()
    pos = nx.spring_layout(G, seed=42)

    hours = np.arange(0, 24, 1)  # 24 time steps

    # Pre-generate demand/supply patterns (sinusoidal + random noise)
    demand_patterns = {n: 100 + 50*np.sin(2*np.pi*hours/24 + n) + np.random.randint(-10,10,len(hours))
                       for n in G.nodes()}
    supply_patterns = {n: 80 + 40*np.cos(2*np.pi*hours/24 + n) + np.random.randint(-10,10,len(hours))
                       for n in G.nodes()}

    fig, ax = plt.subplots(figsize=(7,5))

    def update(frame):
        # update each node's demand/supply
        for n in G.nodes():
            demand = max(0, demand_patterns[n][frame])   # no negative demand
            supply = max(0, supply_patterns[n][frame])   # no negative supply
            G.nodes[n]['demand'] = demand
            G.nodes[n]['supply'] = supply
            G.nodes[n]['net_load'] = demand - supply

        simulate_power_flow(G)
        congested = detect_congestion(G)
        visualize_grid(G, congested, pos, ax, frame)

    animation.FuncAnimation(fig, update, frames=len(hours), interval=1000, repeat=True)
    plt.show()

if __name__ == "__main__":
    run_time_series_simulation()
