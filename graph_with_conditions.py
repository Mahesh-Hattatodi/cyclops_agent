from typing import TypedDict, Literal

class PortfolioState(TypedDict):
    amount_usd: float
    total_usd: float
    target_currency: Literal["INR", "EUR"]
    total_inr: float
    total: float

def cal_total(state: PortfolioState) -> PortfolioState:
    state['total_usd'] = state['amount_usd'] * 1.08
    return state


def convert_to_inr(state: PortfolioState) -> PortfolioState:
    state['total_inr'] = state['amount_usd'] * 85
    return state

def convert_to_eur(state: PortfolioState) -> PortfolioState:
    state['total'] = state['amount_usd'] * 0.9
    return state

def choose_conversion(state: PortfolioState) -> str:
    return state['target_currency']

from langgraph.graph import StateGraph, START, END

builder = StateGraph(PortfolioState)

builder.add_node("cal_total", cal_total)
builder.add_node("convert_to_inr", convert_to_inr)
builder.add_node("convert_to_eur", convert_to_eur)

builder.add_edge(START, "cal_total")
builder.add_conditional_edges(
    "cal_total",
    choose_conversion,
    {
        "INR": "convert_to_inr",
        "EUR": "convert_to_eur"
    }
)
builder.add_edge(["convert_to_inr", "convert_to_eur"], END)

graph = builder.compile()

path = graph.get_graph().draw_mermaid_png()
if isinstance(path, bytes):
    with open("graph_with_conditions.png", "wb") as f:
        f.write(path)

result = graph.invoke({"amount_usd": 1000, "target_currency": "INR"})
print(result)
