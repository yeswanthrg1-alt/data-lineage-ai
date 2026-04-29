import sqlglot
from sqlglot import exp
from dataclasses import dataclass, field
from typing import List, Dict, Set


@dataclass
class ColumnLineage:
    source_table: str
    source_column: str
    target_column: str
    transformation: str = ""


@dataclass
class TableLineage:
    source_tables: Set[str] = field(default_factory=set)
    target_table: str = ""
    columns: List[ColumnLineage] = field(default_factory=list)
    sql_snippet: str = ""


def parse_lineage(sql: str) -> List[TableLineage]:
    lineages = []
    try:
        statements = sqlglot.parse(sql, error_level=sqlglot.ErrorLevel.IGNORE)
    except Exception:
        return lineages

    for stmt in statements:
        if stmt is None:
            continue

        lineage = TableLineage(sql_snippet=stmt.sql()[:300])

        if isinstance(stmt, exp.Insert):
            target = stmt.find(exp.Table)
            if target:
                lineage.target_table = target.name
        elif isinstance(stmt, exp.Create):
            target = stmt.find(exp.Table)
            if target:
                lineage.target_table = target.name
        else:
            lineage.target_table = "result"

        for table in stmt.find_all(exp.Table):
            name = table.name
            if name and name != lineage.target_table:
                lineage.source_tables.add(name)

        for col in stmt.find_all(exp.Column):
            if col.table:
                lineage.columns.append(ColumnLineage(
                    source_table=str(col.table),
                    source_column=col.name,
                    target_column=col.name,
                ))

        lineages.append(lineage)

    return lineages


def extract_cte_lineage(sql: str) -> Dict[str, List[str]]:
    cte_deps: Dict[str, List[str]] = {}
    try:
        for stmt in sqlglot.parse(sql, error_level=sqlglot.ErrorLevel.IGNORE):
            if stmt is None:
                continue
            with_clause = stmt.find(exp.With)
            if with_clause:
                for cte in with_clause.find_all(exp.CTE):
                    cte_name = cte.alias
                    deps = [t.name for t in cte.find_all(exp.Table) if t.name != cte_name]
                    cte_deps[cte_name] = deps
    except Exception:
        pass
    return cte_deps
