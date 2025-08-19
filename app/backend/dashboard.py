import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import random
import io

# ---- Grid setup functions ----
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

def balance_loads(G):
    congested_edges = detect_congestion(G)
    if not congested_edges:
        return
    for u, v in congested_edges:
        for node in (u, v):
            if G.nodes[node]['net_load'] > 0:
                old_demand = G.nodes[node]['demand']
                new_demand = int(old_demand * 0.8)
                G.nodes[node]['demand'] = new_demand
                G.nodes[node]['net_load'] = new_demand - G.nodes[node]['supply']
            if G.nodes[node]['net_load'] < 0:
                old_supply = G.nodes[node]['supply']
                new_supply = int(old_supply * 1.2)
                G.nodes[node]['supply'] = new_supply
                G.nodes[node]['net_load'] = G.nodes[node]['demand'] - new_supply
    simulate_power_flow(G)

def visualize_grid(G, pos, congested_edges=None):
    plt.figure(figsize=(7,5))
    node_colors = []
    for n, d in G.nodes(data=True):
        if d['net_load'] < 0:
            node_colors.append("green")
        elif d['net_load'] > 0:
            node_colors.append("red")
        else:
            node_colors.append("gray")

    edge_colors = []
    widths = []
    for u, v, d in G.edges(data=True):
        congestion_ratio = d['flow'] / d['capacity']
        if congestion_ratio > 1:
            edge_colors.append("red")
        else:
            # heatmap effect (0=green, 1=orange)
            edge_colors.append(plt.cm.YlOrRd(congestion_ratio))
        widths.append(2 + 4*min(congestion_ratio,1))

    nx.draw(G, pos, with_labels=True, node_color=node_colors,
            edge_color=edge_colors, node_size=600, font_size=9, width=widths)
    edge_labels = {(u, v): f"{d['flow']}/{d['capacity']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7)
    st.pyplot(plt)
    plt.close()

def export_data(G):
    data = []
    for n, d in G.nodes(data=True):
        data.append({"type":"node", "id":n, "demand":d['demand'], "supply":d['supply'], "net_load":d['net_load']})
    for u, v, d in G.edges(data=True):
        data.append({"type":"edge", "u":u, "v":v, "flow":d['flow'], "capacity":d['capacity']})
    return pd.DataFrame(data)

# ---- Streamlit App ----
st.title("Interactive Grid Simulation & Optimization Dashboard")

num_nodes = st.sidebar.slider("Number of nodes in grid", 4, 10, 6)
G = create_sample_grid(num_nodes)
pos = nx.spring_layout(G, seed=42)

st.sidebar.markdown("### Node Demand/Supply Controls")
for n in G.nodes():
    demand = st.sidebar.slider(f"Node {n} Demand", 0, 200, G.nodes[n]['demand'])
    supply = st.sidebar.slider(f"Node {n} Supply", 0, 200, G.nodes[n]['supply'])
    G.nodes[n]['demand'] = demand
    G.nodes[n]['supply'] = supply
    G.nodes[n]['net_load'] = demand - supply

# ---- Simulation ----
if st.button("Run Simulation"):
    simulate_power_flow(G)
    congested = detect_congestion(G)
    st.subheader("Simulation Results")
    visualize_grid(G, pos, congested)

if st.button("Run Optimization"):
    balance_loads(G)
    congested = detect_congestion(G)
    st.subheader("After Optimization")
    visualize_grid(G, pos, congested)

# ---- Time-series simulation ----
if st.button("Run Day Simulation"):
    st.subheader("Time-series Simulation (24 hours)")
    for hour in range(24):
        for n in G.nodes():
            G.nodes[n]['demand'] = max(10, int(G.nodes[n]['demand'] * (0.8 + 0.4*np.sin(hour/24*2*np.pi))))
            G.nodes[n]['supply'] = max(10, int(G.nodes[n]['supply'] * (0.9 + 0.3*np.cos(hour/24*2*np.pi))))
            G.nodes[n]['net_load'] = G.nodes[n]['demand'] - G.nodes[n]['supply']
        simulate_power_flow(G)
        congested = detect_congestion(G)
        st.markdown(f"**Hour {hour}**")
        visualize_grid(G, pos, congested)

# ---- Export ----
if st.button("Export Data as CSV"):
    df = export_data(G)
    csv = df.to_csv(index=False)
    st.download_button("Download CSV", csv, "grid_data.csv", "text/csv")
