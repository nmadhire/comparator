# Order Comparator (BigQuery)

Compare two orders (legacy vs. new system) by querying BigQuery tables and producing user-friendly diffs.

## Features
- Python CLI to fetch rows for two order numbers across configured tables
- Aligns rows by table-specific key columns (e.g., `order_nbr`, `item_id`)
- Deep field-by-field diff using DeepDiff
- Pretty console output (Rich) and optional Markdown report

## Prerequisites
- Python 3.9+
- Access to the target BigQuery project and dataset
- Google Cloud auth via either:
  - `GOOGLE_APPLICATION_CREDENTIALS` pointing to a service account JSON, or
  - `gcloud auth application-default login`

## Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Configure
Edit `config.yaml`:
```yaml
project_id: your-gcp-project-id
dataset: your_dataset
tables:
  - name: orders
    key_columns: [order_nbr]
    exclude_columns: [updated_at]
  - name: order_items
    key_columns: [order_nbr, item_id]
    exclude_columns: [updated_at]
```
Environment overrides:
- `BQ_PROJECT_ID` and `BQ_DATASET`

## Run
```bash
order-compare 123456 789012 -c config.yaml -m report.md
```
This will print the comparison to the terminal and write `report.md`.

## Notes
- Each table query is `WHERE order_nbr IN UNNEST(@order_nbrs)`; add extra filters per table via `filters:` in config.
- If your `order_nbr` is numeric in some tables and string in others, we coerce to string for comparison and query parameter.