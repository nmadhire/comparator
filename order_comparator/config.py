from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import yaml


@dataclass
class TableConfig:
    name: str
    key_columns: List[str]
    filters: Optional[str] = None  # additional WHERE fragments, e.g., status != 'CANCELLED'
    exclude_columns: List[str] = field(default_factory=list)


@dataclass
class AppConfig:
    project_id: str
    dataset: str
    tables: List[TableConfig]

    @staticmethod
    def from_dict(d: Dict) -> "AppConfig":
        tables = [
            TableConfig(
                name=t["name"],
                key_columns=t.get("key_columns", ["order_nbr"]),
                filters=t.get("filters"),
                exclude_columns=t.get("exclude_columns", []),
            )
            for t in d.get("tables", [])
        ]
        return AppConfig(project_id=d["project_id"], dataset=d["dataset"], tables=tables)


def load_config(path: str) -> AppConfig:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    # Allow env overrides
    project_id = os.getenv("BQ_PROJECT_ID", raw.get("project_id"))
    dataset = os.getenv("BQ_DATASET", raw.get("dataset"))
    raw["project_id"] = project_id
    raw["dataset"] = dataset
    return AppConfig.from_dict(raw)
