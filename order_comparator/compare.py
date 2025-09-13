from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

try:
    from deepdiff import DeepDiff  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    DeepDiff = None  # type: ignore

from .config import TableConfig


@dataclass
class RowDiff:
    key: Tuple
    differences: Dict


@dataclass
class TableDiff:
    table: str
    only_in_old: List[Dict]
    only_in_new: List[Dict]
    row_diffs: List[RowDiff]


def _row_key(row: Dict, key_columns: List[str]) -> Tuple:
    return tuple(row.get(k) for k in key_columns)


def compare_table(table_cfg: TableConfig, old_rows: List[Dict], new_rows: List[Dict]) -> TableDiff:
    # Exclude columns from comparison
    def strip_excludes(d: Dict) -> Dict:
        return {k: v for k, v in d.items() if k not in table_cfg.exclude_columns}

    old_map: Dict[Tuple, Dict] = {_row_key(r, table_cfg.key_columns): strip_excludes(r) for r in old_rows}
    new_map: Dict[Tuple, Dict] = {_row_key(r, table_cfg.key_columns): strip_excludes(r) for r in new_rows}

    keys_old = set(old_map.keys())
    keys_new = set(new_map.keys())

    only_old_keys = keys_old - keys_new
    only_new_keys = keys_new - keys_old

    only_in_old = [old_map[k] for k in sorted(only_old_keys)]
    only_in_new = [new_map[k] for k in sorted(only_new_keys)]

    common_keys = keys_old & keys_new
    row_diffs: List[RowDiff] = []
    for k in sorted(common_keys):
        if DeepDiff is not None:
            diff = DeepDiff(old_map[k], new_map[k], ignore_order=True, significant_digits=None)
            if diff:
                row_diffs.append(
                    RowDiff(key=k, differences=diff.to_dict() if hasattr(diff, "to_dict") else dict(diff))
                )
        else:
            # Fallback shallow diff: compare common keys; mark changed/added/removed
            a, b = old_map[k], new_map[k]
            changed = {}
            keys_a = set(a.keys())
            keys_b = set(b.keys())
            for key in sorted(keys_a & keys_b):
                if a.get(key) != b.get(key):
                    changed[f"root['{key}']"] = {"old_value": a.get(key), "new_value": b.get(key)}
            removed = [f"root['{key}']" for key in sorted(keys_a - keys_b)]
            added = [f"root['{key}']" for key in sorted(keys_b - keys_a)]
            if changed or removed or added:
                row_diffs.append(
                    RowDiff(
                        key=k,
                        differences={
                            "values_changed": changed,
                            "dictionary_item_removed": removed,
                            "dictionary_item_added": added,
                        },
                    )
                )

    return TableDiff(
        table=table_cfg.name,
        only_in_old=only_in_old,
        only_in_new=only_in_new,
        row_diffs=row_diffs,
    )
