from order_comparator.compare import compare_table
from order_comparator.config import TableConfig


def test_compare_basic():
    tbl = TableConfig(name="orders", key_columns=["order_nbr"], exclude_columns=["updated_at"])
    old_rows = [
        {"order_nbr": "A", "status": "CREATED", "amount": 100, "updated_at": "x"},
        {"order_nbr": "B", "status": "PAID", "amount": 200, "updated_at": "x"},
    ]
    new_rows = [
        {"order_nbr": "A", "status": "PAID", "amount": 100, "updated_at": "y"},
        {"order_nbr": "C", "status": "CREATED", "amount": 300, "updated_at": "y"},
    ]
    td = compare_table(tbl, old_rows, new_rows)
    assert len(td.only_in_old) == 1  # B
    assert len(td.only_in_new) == 1  # C
    assert len(td.row_diffs) == 1  # A differs in status
