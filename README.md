# data-lineage-ai

Auto-generate data lineage from SQL pipelines using Claude AI. Paste a SQL file → get a Mermaid diagram, JSON graph, or markdown report showing source-to-target data flow.

Built by a Data Management Analyst who spent years manually documenting lineage in Collibra — this automates the tedious part.

## Features

- Parse complex SQL: CTEs, JOINs, subqueries, INSERT...SELECT, CREATE TABLE AS
- AI-enhanced node descriptions via Claude (optional)
- Three output formats: Mermaid flowchart, JSON graph, Markdown report
- CTE dependency tree extraction
- Pipe-friendly CLI — works with stdin

## Install

```bash
pip install -r requirements.txt
```

## Usage

```bash
# From a SQL file
python -m lineage.cli --file examples/sample_pipeline.sql --output mermaid

# From stdin
cat pipeline.sql | python -m lineage.cli

# With AI descriptions (requires ANTHROPIC_API_KEY)
export ANTHROPIC_API_KEY=your_key
python -m lineage.cli --file pipeline.sql --output all --save lineage_report.md

# JSON output for downstream tools
python -m lineage.cli --file pipeline.sql --output json | jq '.edges'
```

## Example Output

```mermaid
flowchart LR
    transactions["transactions"]
    accounts["accounts"]
    raw_transactions["raw_transactions\nFiltered 90-day transactions"]
    transactions --> raw_transactions
    accounts --> raw_transactions
    raw_transactions --> customer_aggregates
    customer_aggregates --> risk_flagged
    customer_profile --> risk_flagged
    risk_flagged --> customer_risk_summary
```

## Stack

- `sqlglot` — SQL parser (supports 20+ dialects)
- `anthropic` — Claude API for business descriptions
- `rich` — terminal output
- `click` — CLI

## Environment Variables

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Required for AI-enhanced descriptions |
