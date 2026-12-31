"""Static and interactive visualizations for schedule-risk results."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Mapping, Optional, Tuple
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx

from .cpm import NodeMap, critical_edges
from .config import TASK_NAMES


def _save(fig, path: Optional[Path]):
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=180, bbox_inches="tight")


def plot_duration_histogram(no_ai, ai, path: Optional[Path] = None):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(no_ai, bins=20, alpha=0.6, label="No AI", edgecolor="black")
    ax.hist(ai, bins=20, alpha=0.6, label="With AI", edgecolor="black")
    ax.axvline(np.percentile(no_ai, 95), linestyle="--", linewidth=2, label="No-AI P95")
    ax.axvline(np.percentile(ai, 95), linestyle="--", linewidth=2, label="AI P95")
    ax.set(title="Project Duration Distribution", xlabel="Project duration (days)", ylabel="Frequency")
    ax.grid(alpha=0.3)
    ax.legend()
    _save(fig, path)
    return fig


def empirical_cdf(data):
    x = np.sort(np.asarray(data))
    y = np.arange(1, len(x) + 1) / len(x)
    return x, y


def plot_cdf(no_ai, ai, path: Optional[Path] = None):
    x0, y0 = empirical_cdf(no_ai)
    x1, y1 = empirical_cdf(ai)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(x0, y0, linewidth=2, label="No AI")
    ax.plot(x1, y1, linewidth=2, label="With AI")
    ax.axhline(0.95, linestyle="--", label="P95 threshold")
    ax.set(title="CDF of Project Completion Time", xlabel="Project duration (days)", ylabel="Probability of completion")
    ax.grid(alpha=0.3)
    ax.legend()
    _save(fig, path)
    return fig


def plot_critical_frequencies(table: pd.DataFrame, path: Optional[Path] = None):
    ax = table.plot(kind="bar", figsize=(10, 6))
    ax.set(title="Critical Path Frequency: AI vs No AI", xlabel="Task", ylabel="Critical frequency (%)")
    ax.grid(alpha=0.3, axis="y")
    ax.tick_params(axis="x", rotation=0)
    fig = ax.figure
    _save(fig, path)
    return fig


def plot_emissions(no_ai, ai, path: Optional[Path] = None):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(no_ai, bins=20, alpha=0.6, label="No AI", edgecolor="black")
    ax.hist(ai, bins=20, alpha=0.6, label="With AI", edgecolor="black")
    ax.set(title="Illustrative Delay-Induced Emissions", xlabel="Emissions (tCO2)", ylabel="Frequency")
    ax.grid(alpha=0.3)
    ax.legend()
    _save(fig, path)
    return fig


def _hierarchical_positions(nodes: NodeMap) -> Dict[str, Tuple[float, float]]:
    generations = list(nx.topological_generations(_to_graph(nodes)))
    positions: Dict[str, Tuple[float, float]] = {}
    for level, generation in enumerate(generations):
        members = list(generation)
        offset = (len(members) - 1) / 2.0
        for index, task in enumerate(members):
            positions[task] = (float(level), float(offset - index))
    return positions


def _to_graph(nodes: NodeMap) -> nx.DiGraph:
    graph = nx.DiGraph()
    graph.add_nodes_from(nodes)
    for task, data in nodes.items():
        for succ in data["succ"]:
            graph.add_edge(task, succ)
    return graph


def plot_pert(nodes: NodeMap, title: str, path: Optional[Path] = None):
    graph = _to_graph(nodes)
    pos = _hierarchical_positions(nodes)
    cp_edges = set(critical_edges(nodes))
    normal_edges = [edge for edge in graph.edges if edge not in cp_edges]
    node_colors = ["salmon" if bool(nodes[n]["CP"]) else "lightblue" for n in graph.nodes]
    labels = {
        n: f"{n}\n{TASK_NAMES.get(n, n)}\nES {nodes[n]['ES']} | EF {nodes[n]['EF']}\nLS {nodes[n]['LS']} | LF {nodes[n]['LF']}"
        for n in graph.nodes
    }

    fig, ax = plt.subplots(figsize=(14, 7))
    nx.draw_networkx_nodes(graph, pos, node_size=3300, node_color=node_colors, edgecolors="black", ax=ax)
    nx.draw_networkx_labels(graph, pos, labels=labels, font_size=7, ax=ax)
    nx.draw_networkx_edges(graph, pos, edgelist=normal_edges, width=2, arrowsize=20, ax=ax)
    nx.draw_networkx_edges(graph, pos, edgelist=list(cp_edges), width=4, arrowsize=24, edge_color="red", ax=ax)
    ax.set_title(title)
    ax.axis("off")
    _save(fig, path)
    return fig


def plot_gantt(nodes: NodeMap, title: str, path: Optional[Path] = None):
    ordered = sorted(nodes, key=lambda t: (int(nodes[t]["ES"]), t))
    fig, ax = plt.subplots(figsize=(11, 6))
    for row, task in enumerate(ordered):
        start = int(nodes[task]["ES"])
        duration = int(nodes[task]["dur"])
        ax.barh(row, duration, left=start, edgecolor="black")
        ax.text(start + duration / 2, row, task, ha="center", va="center")
    ax.set_yticks(range(len(ordered)), [TASK_NAMES.get(t, t) for t in ordered])
    ax.invert_yaxis()
    ax.set(title=title, xlabel="Time (days)", ylabel="Activity")
    ax.grid(alpha=0.25, axis="x")
    _save(fig, path)
    return fig


def write_interactive_pert(nodes: NodeMap, title: str, path: Path):
    import plotly.graph_objects as go

    graph = _to_graph(nodes)
    pos = _hierarchical_positions(nodes)
    cp_edges = set(critical_edges(nodes))
    fig = go.Figure()
    for source, target in graph.edges:
        x0, y0 = pos[source]
        x1, y1 = pos[target]
        critical = (source, target) in cp_edges
        fig.add_trace(
            go.Scatter(
                x=[x0, x1], y=[y0, y1], mode="lines",
                line={"width": 5 if critical else 2, "color": "red" if critical else "gray"},
                hoverinfo="skip", showlegend=False,
            )
        )
    for task in graph.nodes:
        data = nodes[task]
        fig.add_trace(
            go.Scatter(
                x=[pos[task][0]], y=[pos[task][1]], mode="markers+text", text=[task],
                textposition="middle center", showlegend=False,
                marker={"size": 55, "color": "salmon" if data["CP"] else "lightblue", "line": {"width": 2, "color": "black"}},
                hovertemplate=(
                    f"<b>{task}: {TASK_NAMES.get(task, task)}</b><br>"
                    f"Duration: {data['dur']}<br>ES/EF: {data['ES']}/{data['EF']}<br>"
                    f"LS/LF: {data['LS']}/{data['LF']}<br>Float: {data['float']}<extra></extra>"
                ),
            )
        )
    fig.update_layout(title=title, xaxis={"visible": False}, yaxis={"visible": False}, template="plotly_white")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(path, include_plotlyjs="cdn")
    return fig
