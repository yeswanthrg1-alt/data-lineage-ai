import json
from typing import List, Dict
from .parser import TableLineage


def to_mermaid(lineages: List[TableLineage], descriptions: Dict[str, str] = None) -> str:
    lines = ["flowchart LR"]
    seen_edges: set = set()
    descriptions = descriptions or {}

    for lineage in lineages:
        target = lineage.target_table.replace(" ", "_").replace("-", "_")
        desc = descriptions.get(lineage.target_table, "")
        label = f"{lineage.target_table}\\n{desc[:40]}" if desc else lineage.target_table
        lines.append(f'    {target}["{label}"]')

        for src in lineage.source_tables:
            src_id = src.replace(" ", "_").replace("-", "_")
            edge = f"{src_id} --> {target}"
            if edge not in seen_edges:
                lines.append(f"    {src_id}[{src}]")
                lines.append(f"    {edge}")
                seen_edges.add(edge)

    return "\n".join(lines)


def to_json(lineages: List[TableLineage]) -> dict:
    nodes = list({t for l in lineages for t in list(l.source_tables) + [l.target_table]})
    edges = [
        {"from": src, "to": l.target_table}
        for l in lineages
        for src in l.source_tables
    ]
    return {
        "nodes": nodes,
        "edges": edges,
        "lineages": [
            {
                "target": l.target_table,
                "sources": list(l.source_tables),
                "columns": [
                    {
                        "source_table": c.source_table,
                        "source_column": c.source_column,
                        "target_column": c.target_column,
                    }
                    for c in l.columns
                ],
            }
            for l in lineages
        ],
    }


def to_markdown(lineages: List[TableLineage], descriptions: Dict[str, str] = None) -> str:
    descriptions = descriptions or {}
    lines = ["# Data Lineage Report\n"]

    for i, lineage in enumerate(lineages, 1):
        lines.append(f"## Step {i}: `{lineage.target_table}`")
        desc = descriptions.get(lineage.target_table, "")
        if desc:
            lines.append(f"\n> {desc}\n")
        lines.append(f"**Sources:** {', '.join(f'`{s}`' for s in lineage.source_tables) or 'raw input'}")
        if lineage.columns:
            lines.append("\n**Column Mappings:**")
            lines.append("| Source Table | Source Column | Target Column |")
            lines.append("|---|---|---|")
            for col in lineage.columns[:20]:
                lines.append(f"| `{col.source_table}` | `{col.source_column}` | `{col.target_column}` |")
        lines.append("")

    return "\n".join(lines)
