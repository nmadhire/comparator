from __future__ import annotations

from typing import Dict, Iterable, List, Sequence

from google.cloud import bigquery

from .config import AppConfig, TableConfig


class BigQueryClient:
    def __init__(self, project_id: str | None = None):
        # Uses default credentials. Ensure GOOGLE_APPLICATION_CREDENTIALS is set or gcloud auth login
        self.client = bigquery.Client(project=project_id)

    def fetch_rows_for_orders(
        self,
        dataset: str,
        table: TableConfig,
        order_numbers: Sequence[str | int],
    ) -> List[Dict]:
        table_fqn = f"`{self.client.project}.{dataset}.{table.name}`"
        query = f"""
            SELECT *
            FROM {table_fqn}
            WHERE order_nbr IN UNNEST(@order_nbrs)
        """
        if table.filters:
            query += f" AND ({table.filters})"

        job_config = bigquery.QueryJobConfig(
            query_parameters=[bigquery.ArrayQueryParameter("order_nbrs", "STRING", [str(x) for x in order_numbers])]
        )

        result = self.client.query(query, job_config=job_config).result()
        rows = [dict(row.items()) for row in result]
        return rows


def fetch_all_tables(app_config: AppConfig, order_old: str, order_new: str) -> Dict[str, Dict[str, List[Dict]]]:
    """Return data by table name: { table: { 'old': [...], 'new': [...] } }"""
    bq = BigQueryClient(project_id=app_config.project_id)
    data: Dict[str, Dict[str, List[Dict]]] = {}
    for table in app_config.tables:
        rows = bq.fetch_rows_for_orders(app_config.dataset, table, [order_old, order_new])
        part: Dict[str, List[Dict]] = {"old": [], "new": []}
        for r in rows:
            if str(r.get("order_nbr")) == str(order_old):
                part["old"].append(r)
            elif str(r.get("order_nbr")) == str(order_new):
                part["new"].append(r)
        data[table.name] = part
    return data
