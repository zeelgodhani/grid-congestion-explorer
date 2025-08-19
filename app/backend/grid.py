import networkx as nx
import matplotlib.pyplot as plt
import random

def create_sample_grid(num_nodes=10):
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


def visualize_grid(G, congested_edges):
    pos = nx.spring_layout(G, seed=42)  # consistent layout

    # Node colors
    node_colors = []
    for n, d in G.nodes(data=True):
        if d['net_load'] < 0:
            node_colors.append("green")  # generator
        elif d['net_load'] > 0:
            node_colors.append("red")    # consumer
        else:
            node_colors.append("gray")   # balanced

    # Edge colors
    edge_colors = []
    for u, v in G.edges():
        if (u, v) in congested_edges or (v, u) in congested_edges:
            edge_colors.append("red")
        else:
            edge_colors.append("black")

    # Draw
    plt.figure(figsize=(8, 6))
    nx.draw(G, pos, with_labels=True, node_color=node_colors, edge_color=edge_colors,
            node_size=700, font_size=10, width=2)

    # Edge labels (flow/capacity)
    edge_labels = {(u, v): f"{d['flow']}/{d['capacity']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)

    plt.title("Toy Power Grid Simulation")
    plt.show()


if __name__ == "__main__":
    grid = create_sample_grid()
    grid = simulate_power_flow(grid)
    congested = detect_congestion(grid)

    print("Congested Edges:", congested)

    visualize_grid(grid, congested)
