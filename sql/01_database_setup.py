"""
Stage 4 — Script 01: SQLite Database Setup & Verified Data Import
Project: Supply Chain Analytics & Optimization

Reads the Stage 2 cleaned CSV strictly read-only:
    data/processed/supply_chain_cleaned.csv (180,519 rows x 39 columns)

Creates (or cleanly recreates) the SQLite database:
    data/processed/supply_chain.db

Table:
    supply_chain (39 original cleaned columns, Order Item Id PRIMARY KEY, NULLs preserved)

Indexes:
    11 single- and composite-column indexes optimized for analytical queries.

Usage:
    python sql/01_database_setup.py
"""

from __future__ import annotations

import csv
import hashlib
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "processed" / "supply_chain_cleaned.csv"
DB_PATH = PROJECT_ROOT / "data" / "processed" / "supply_chain.db"

PII_FORBIDDEN = {
    "Customer Password",
    "Customer Email",
    "Customer Fname",
    "Customer Lname",
    "Customer Street",
}

# Exact 39-column schema preserving cleaned CSV column names and SQLite affinity types
SCHEMA_COLUMNS: list[tuple[str, str]] = [
    ("Type", "TEXT NOT NULL"),
    ("Days for shipping (real)", "INTEGER NOT NULL"),
    ("Days for shipment (scheduled)", "INTEGER NOT NULL"),
    ("Benefit per order", "REAL NOT NULL"),
    ("Delivery Status", "TEXT NOT NULL"),
    ("Late_delivery_risk", "INTEGER NOT NULL"),
    ("Category Id", "INTEGER NOT NULL"),
    ("Category Name", "TEXT NOT NULL"),
    ("Customer City", "TEXT NOT NULL"),
    ("Customer Country", "TEXT NOT NULL"),
    ("Customer Id", "INTEGER NOT NULL"),
    ("Customer Segment", "TEXT NOT NULL"),
    ("Customer State", "TEXT NOT NULL"),
    ("Customer Zipcode", "INTEGER"),
    ("Department Id", "INTEGER NOT NULL"),
    ("Department Name", "TEXT NOT NULL"),
    ("Latitude", "REAL NOT NULL"),
    ("Longitude", "REAL NOT NULL"),
    ("Market", "TEXT NOT NULL"),
    ("Order City", "TEXT NOT NULL"),
    ("Order Country", "TEXT NOT NULL"),
    ("order date (DateOrders)", "TEXT NOT NULL"),
    ("Order Id", "INTEGER NOT NULL"),
    ("Order Item Discount", "REAL NOT NULL"),
    ("Order Item Discount Rate", "REAL NOT NULL"),
    ("Order Item Id", "INTEGER PRIMARY KEY"),
    ("Order Item Profit Ratio", "REAL NOT NULL"),
    ("Order Item Quantity", "INTEGER NOT NULL"),
    ("Sales", "REAL NOT NULL"),
    ("Order Item Total", "REAL NOT NULL"),
    ("Order Region", "TEXT NOT NULL"),
    ("Order State", "TEXT NOT NULL"),
    ("Order Status", "TEXT NOT NULL"),
    ("Order Zipcode", "INTEGER"),
    ("Product Card Id", "INTEGER NOT NULL"),
    ("Product Name", "TEXT NOT NULL"),
    ("Product Price", "REAL NOT NULL"),
    ("shipping date (DateOrders)", "TEXT NOT NULL"),
    ("Shipping Mode", "TEXT NOT NULL"),
]

INDEX_DEFINITIONS: list[tuple[str, str]] = [
    ("idx_sc_order_id", '"Order Id"'),
    ("idx_sc_customer_id", '"Customer Id"'),
    ("idx_sc_product_card_id", '"Product Card Id"'),
    ("idx_sc_category_id", '"Category Id"'),
    ("idx_sc_order_date", '"order date (DateOrders)"'),
    ("idx_sc_market_region", '"Market", "Order Region"'),
    ("idx_sc_shipping_mode", '"Shipping Mode"'),
    ("idx_sc_delivery_status", '"Delivery Status"'),
    ("idx_sc_order_status", '"Order Status"'),
    ("idx_sc_customer_segment", '"Customer Segment"'),
    ("idx_sc_dept_category", '"Department Name", "Category Name"'),
]

INT_COLS = {name for name, ctype in SCHEMA_COLUMNS if "INTEGER" in ctype}
REAL_COLS = {name for name, ctype in SCHEMA_COLUMNS if "REAL" in ctype}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def cast_value(col_name: str, raw_val: str):
    """Preserve empty CSV cells as SQL NULL; convert numeric strings cleanly."""
    if raw_val == "" or raw_val is None:
        return None
    if col_name in INT_COLS:
        # Defensive check in case a float string like "725.0" appears
        return int(float(raw_val)) if "." in raw_val else int(raw_val)
    if col_name in REAL_COLS:
        return float(raw_val)
    return raw_val


def build_database(csv_path: Path = CSV_PATH, db_path: Path = DB_PATH) -> dict:
    if not csv_path.exists():
        raise FileNotFoundError(f"Cleaned dataset not found: {csv_path}")

    csv_sha_before = sha256_file(csv_path)

    # Recreate cleanly from scratch so setup script is fully idempotent
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    col_defs_sql = ",\n    ".join(f'"{name}" {ctype}' for name, ctype in SCHEMA_COLUMNS)
    create_sql = f"CREATE TABLE supply_chain (\n    {col_defs_sql}\n);"
    expected_cols = [name for name, _ in SCHEMA_COLUMNS]
    placeholders = ", ".join("?" for _ in expected_cols)
    quoted_cols = ", ".join(f'"{c}"' for c in expected_cols)
    insert_sql = f"INSERT INTO supply_chain ({quoted_cols}) VALUES ({placeholders});"

    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        conn.execute("PRAGMA foreign_keys = ON;")

        conn.execute(create_sql)

        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.reader(fh)
            header = next(reader)

            leaked = [c for c in header if c in PII_FORBIDDEN]
            if leaked:
                raise ValueError(f"Privacy violation — forbidden PII columns found: {leaked}")
            if header != expected_cols:
                raise ValueError(
                    f"CSV header mismatch.\nExpected: {expected_cols}\nGot:      {header}"
                )

            batch = []
            batch_size = 10_000
            total_inserted = 0

            with conn:
                for row in reader:
                    if len(row) != len(expected_cols):
                        raise ValueError(
                            f"Row {total_inserted + 1} has {len(row)} fields; expected {len(expected_cols)}"
                        )
                    casted = tuple(cast_value(expected_cols[i], row[i]) for i in range(len(expected_cols)))
                    batch.append(casted)
                    if len(batch) >= batch_size:
                        conn.executemany(insert_sql, batch)
                        total_inserted += len(batch)
                        batch.clear()
                if batch:
                    conn.executemany(insert_sql, batch)
                    total_inserted += len(batch)

        # Create analytical indexes
        with conn:
            for idx_name, idx_cols in INDEX_DEFINITIONS:
                conn.execute(f"CREATE INDEX {idx_name} ON supply_chain ({idx_cols});")

        # Update SQLite query planner statistics
        conn.execute("ANALYZE;")

        # Checkpoint WAL into single clean portable .db file
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
        conn.execute("PRAGMA journal_mode = DELETE;")

        # Internal verification
        row_count = conn.execute("SELECT COUNT(*) FROM supply_chain;").fetchone()[0]
        unique_orders = conn.execute('SELECT COUNT(DISTINCT "Order Id") FROM supply_chain;').fetchone()[0]
        table_info = conn.execute("PRAGMA table_info(supply_chain);").fetchall()
        index_list = conn.execute("PRAGMA index_list(supply_chain);").fetchall()
        null_cust_zip = conn.execute('SELECT COUNT(*) FROM supply_chain WHERE "Customer Zipcode" IS NULL;').fetchone()[0]
        null_ord_zip = conn.execute('SELECT COUNT(*) FROM supply_chain WHERE "Order Zipcode" IS NULL;').fetchone()[0]

    finally:
        conn.close()

    csv_sha_after = sha256_file(csv_path)
    assert csv_sha_before == csv_sha_after, "CRITICAL: Cleaned CSV was modified!"
    assert row_count == total_inserted, f"Row count mismatch: DB={row_count}, inserted={total_inserted}"

    db_size_bytes = db_path.stat().st_size
    summary = {
        "database_path": str(db_path.relative_to(PROJECT_ROOT)),
        "database_size_bytes": db_size_bytes,
        "database_size_mb": round(db_size_bytes / (1024 ** 2), 2),
        "table_name": "supply_chain",
        "column_count": len(table_info),
        "row_count": row_count,
        "unique_orders": unique_orders,
        "index_count": len(index_list),
        "indexes": [row[1] for row in index_list],
        "null_customer_zipcode": null_cust_zip,
        "null_order_zipcode": null_ord_zip,
        "csv_sha256_unchanged": csv_sha_after,
    }
    return summary


def main() -> int:
    print("Building SQLite database from data/processed/supply_chain_cleaned.csv ...")
    info = build_database()
    print(f"[OK] Database created: {info['database_path']} ({info['database_size_mb']:.2f} MB)")
    print(f"[OK] Table '{info['table_name']}': {info['row_count']:,} rows x {info['column_count']} columns")
    print(f"[OK] Unique orders: {info['unique_orders']:,}")
    print(f"[OK] NULLs preserved — Customer Zipcode: {info['null_customer_zipcode']:,} | Order Zipcode: {info['null_order_zipcode']:,}")
    print(f"[OK] Indexes created ({info['index_count']}): {', '.join(info['indexes'])}")
    print(f"[OK] Source CSV SHA-256 unchanged: {info['csv_sha256_unchanged']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
