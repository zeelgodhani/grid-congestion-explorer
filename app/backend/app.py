from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.grid import create_sample_grid, simulate_power_flow, detect_congestion, balance_loads

app = FastAPI(title="Grid Maps Prototype API")

# Enable CORS so React frontend can call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global grid instance
GRID = create_sample_grid()
simulate_power_flow(GRID)

@app.get("/grid")
def get_grid_state():
    nodes = {n: data for n, data in GRID.nodes(data=True)}
    edges = {f"{u}-{v}": data for u, v, data in GRID.edges(data=True)}
    congested_edges = detect_congestion(GRID)
    return {"nodes": nodes, "edges": edges, "congested": congested_edges}

@app.post("/update_node/{node_id}")
def update_node(node_id: int, demand: int = None, supply: int = None):
    if demand is not None:
        GRID.nodes[node_id]["demand"] = demand
    if supply is not None:
        GRID.nodes[node_id]["supply"] = supply
    GRID.nodes[node_id]["net_load"] = GRID.nodes[node_id]["demand"] - GRID.nodes[node_id]["supply"]
    simulate_power_flow(GRID)
    congested_edges = detect_congestion(GRID)
    return {"nodes": dict(GRID.nodes(data=True)), "edges": dict(GRID.edges(data=True)), "congested": congested_edges}

@app.post("/optimize")
def optimize_grid():
    balance_loads(GRID)
    congested_edges = detect_congestion(GRID)
    return {"nodes": dict(GRID.nodes(data=True)), "edges": dict(GRID.edges(data=True)), "congested": congested_edges}
