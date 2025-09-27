from typing import TypedDict

class PortfolioState(TypedDict):
    amount_usd: float
    total_usd: float
    total_inr: float

def cal_total(state: PortfolioState) -> PortfolioState:
    state['total_usd'] = state['amount_usd'] * 1.08
    return state

def convert_to_inr(state: PortfolioState) -> PortfolioState:
    state['total_inr'] = state['amount_usd'] * 85
    return state

from langgraph.graph import StateGraph, START, END

builder = StateGraph(PortfolioState)

builder.add_node("cal_total", cal_total)
builder.add_node("convert_to_inr", convert_to_inr)

builder.add_edge(START, "cal_total")
builder.add_edge("cal_total", "convert_to_inr")
builder.add_edge("convert_to_inr", END)

graph = builder.compile()

from IPython.display import Image, display
import pathlib

path = graph.get_graph().draw_mermaid_png()

if isinstance(path, bytes):
    with open("graph.png", "wb") as f:
        f.write(path)

state = PortfolioState()
state["amount_usd"] = 1000

result = graph.invoke(state)
print(result)