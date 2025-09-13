from __future__ import annotations

from typing import List, Dict, Any

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
except Exception:  # pragma: no cover - optional dependency
    Console = None
    Table = None
    Panel = None
    Text = None

from .compare import TableDiff, RowDiff


def _format_value(v: Any) -> str:
    return "" if v is None else str(v)


def render_console(diffs: List[TableDiff]) -> None:
    if Console is None:
        # Plain-text fallback
        for td in diffs:
            print(f"Table: {td.table}")
            print(f"  Only in old: {len(td.only_in_old)} | Only in new: {len(td.only_in_new)} | Row diffs: {len(td.row_diffs)}")
            for rd in td.row_diffs:
                key_str = ", ".join(_format_value(k) for k in rd.key)
                print(f"  Differences for key ({key_str})")
                values_changed = rd.differences.get("values_changed", {})
                for path, info in values_changed.items():
                    print(f"    {path}: {info.get('old_value')} -> {info.get('new_value')}")
                for path in rd.differences.get("dictionary_item_removed", []):
                    print(f"    {path}: present -> missing")
                for path in rd.differences.get("dictionary_item_added", []):
                    print(f"    {path}: missing -> present")
        return

    console = Console()
    for td in diffs:
        header = Text(f"Table: {td.table}", style="bold cyan")
        summary = Table(show_header=True, header_style="bold magenta")
        summary.add_column("Only in old", justify="right")
        summary.add_column("Only in new", justify="right")
        summary.add_column("Row diffs", justify="right")
        summary.add_row(str(len(td.only_in_old)), str(len(td.only_in_new)), str(len(td.row_diffs)))
        console.print(Panel.fit(summary, title=header))

        # Show detailed row diffs
        for rd in td.row_diffs:
            key_str = ", ".join(_format_value(k) for k in rd.key)
            console.print(Text(f"Differences for key ({key_str})", style="bold yellow"))
            t = Table(show_header=True)
            t.add_column("Path")
            t.add_column("Old")
            t.add_column("New")

            # DeepDiff dict keys: values_changed, type_changes, dictionary_item_added, removed, etc.
            values_changed = rd.differences.get("values_changed", {})
            for path, info in values_changed.items():
                t.add_row(path, _format_value(info.get("old_value")), _format_value(info.get("new_value")))

            type_changes = rd.differences.get("type_changes", {})
            for path, info in type_changes.items():
                t.add_row(path, _format_value(info.get("old_value")), _format_value(info.get("new_value")))

            # added/removed items
            for path in rd.differences.get("dictionary_item_removed", []):
                t.add_row(path, "<present>", "<missing>")
            for path in rd.differences.get("dictionary_item_added", []):
                t.add_row(path, "<missing>", "<present>")

            console.print(t)


def write_markdown(diffs: List[TableDiff]) -> str:
    lines: List[str] = ["# Order Comparison Report\n"]
    for td in diffs:
        lines.append(f"\n## Table: {td.table}\n")
        lines.append(f"- Only in old: {len(td.only_in_old)}\n")
        lines.append(f"- Only in new: {len(td.only_in_new)}\n")
        lines.append(f"- Row diffs: {len(td.row_diffs)}\n")

        for rd in td.row_diffs:
            key_str = ", ".join(_format_value(k) for k in rd.key)
            lines.append(f"\n### Key: ({key_str})\n")
            lines.append("| Path | Old | New |\n|---|---|---|\n")
            values_changed = rd.differences.get("values_changed", {})
            for path, info in values_changed.items():
                lines.append(f"| {path} | {info.get('old_value')} | {info.get('new_value')} |\n")
            type_changes = rd.differences.get("type_changes", {})
            for path, info in type_changes.items():
                lines.append(f"| {path} | {info.get('old_value')} | {info.get('new_value')} |\n")
            for path in rd.differences.get("dictionary_item_removed", []):
                lines.append(f"| {path} | <present> | <missing> |\n")
            for path in rd.differences.get("dictionary_item_added", []):
                lines.append(f"| {path} | <missing> | <present> |\n")
    return "".join(lines)
