"""
Penyimpanan pesanan bersama (customer + seller).
File: data/shared_orders.json dan data/customer_orders.json (disamakan).

Status alur:
  pending   → menunggu konfirmasi seller
  accepted  → seller sudah Acc
  shipped   → seller sudah kirim (dalam perjalanan)
  completed → selesai
  rejected  → ditolak seller
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

STATUS_LABELS = {
    "pending": "Menunggu Konfirmasi",
    "accepted": "Sedang di Proses",
    "shipped": "Sedang di Antar",
    "completed": "Paket Diterima",
    "rejected": "Ditolak",
    "paid": "Menunggu Konfirmasi",
    "processing": "Sedang di Proses",
}

ALLOWED_TRANSITIONS = {
    "pending": {"accepted", "rejected"},
    "paid": {"accepted", "rejected"},
    "processing": {"accepted", "rejected", "shipped"},
    "accepted": {"shipped", "rejected"},
    "shipped": {"completed"},
    "completed": set(),
    "rejected": set(),
}


def _data_dir(folder: str | Path | None = None) -> Path:
    if folder:
        d = Path(folder)
    else:
        d = Path(__file__).resolve().parents[1] / "data"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _paths(folder: str | Path | None = None) -> tuple[Path, Path]:
    d = _data_dir(folder)
    return d / "shared_orders.json", d / "customer_orders.json"


def _read_file(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _write_file(path: Path, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)


def load_orders(folder: str | Path | None = None) -> list[dict]:
    shared, customer = _paths(folder)
    a = _read_file(shared)
    b = _read_file(customer)
    # merge by order_id, prefer shared (lebih baru dari update seller)
    by_id: dict[str, dict] = {}
    for row in b + a:
        key = str(row.get("order_id") or row.get("order_code") or id(row))
        by_id[key] = row
    rows = list(by_id.values())

    def sort_key(r):
        return str(r.get("updated_at") or r.get("ordered_at") or "")

    rows.sort(key=sort_key, reverse=True)
    return rows


def save_orders(rows: list[dict], folder: str | Path | None = None) -> None:
    shared, customer = _paths(folder)
    _write_file(shared, rows)
    _write_file(customer, rows)


def upsert_order(order: dict, folder: str | Path | None = None) -> dict:
    rows = load_orders(folder)
    key = str(order.get("order_id") or order.get("order_code") or "")
    found = False
    for i, row in enumerate(rows):
        k = str(row.get("order_id") or row.get("order_code") or "")
        if k and k == key:
            rows[i] = order
            found = True
            break
    if not found:
        rows.insert(0, order)
    save_orders(rows, folder)
    return order


def update_status(
    order_id: str,
    new_status: str,
    folder: str | Path | None = None,
    note: str = "",
) -> tuple[bool, str, dict | None]:
    new_status = str(new_status).strip().lower()
    rows = load_orders(folder)
    target = None
    idx = -1
    for i, row in enumerate(rows):
        oid = str(row.get("order_id") or "")
        ocode = str(row.get("order_code") or "")
        if order_id in (oid, ocode):
            target = row
            idx = i
            break
    if target is None:
        return False, "Pesanan tidak ditemukan.", None

    cur = str(target.get("status") or "pending").lower()
    allowed = ALLOWED_TRANSITIONS.get(cur, set())
    if new_status not in allowed and new_status != cur:
        return False, f"Tidak bisa ubah status {cur} → {new_status}.", None

    target["status"] = new_status
    target["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hist = list(target.get("status_history") or [])
    hist.append({"status": new_status, "at": target["updated_at"], "note": note})
    target["status_history"] = hist
    rows[idx] = target
    save_orders(rows, folder)
    return True, f"Status pesanan menjadi {STATUS_LABELS.get(new_status, new_status)}.", target


def status_label(status: str) -> str:
    return STATUS_LABELS.get(str(status).lower(), str(status))
