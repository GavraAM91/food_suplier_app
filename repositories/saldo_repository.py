from __future__ import annotations

import uuid
from typing import Any

from storage.database import Database as DB


class SaldoRepository:
    """Repository untuk membaca, top-up, potong, dan mencatat riwayat mutasi saldo di PostgreSQL."""

    def ambil_saldo(self, user_id: str) -> float:
        rows = DB.select(
            "SELECT COALESCE(saldo, 0) AS saldo FROM users WHERE user_id = %s",
            (user_id,),
        )
        if not rows:
            return 0.0
        return float(rows[0]["saldo"] or 0)

    def topup_saldo(self, user_id: str, jumlah: float, keterangan: str = "Top-up saldo") -> float:
        if jumlah <= 0:
            raise ValueError("Jumlah top-up harus lebih dari 0.")

        with DB.transaction() as (_, cursor):
            cursor.execute(
                "SELECT COALESCE(saldo, 0) AS saldo FROM users WHERE user_id = %s FOR UPDATE",
                (user_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"User '{user_id}' tidak ditemukan.")

            saldo_sebelum = float(row["saldo"] or 0)
            saldo_sesudah = saldo_sebelum + float(jumlah)

            cursor.execute(
                "UPDATE users SET saldo = %s WHERE user_id = %s",
                (saldo_sesudah, user_id),
            )
            cursor.execute(
                """
                INSERT INTO saldo_transactions (
                    transaction_id, user_id, order_id, tipe, jumlah,
                    saldo_sebelum, saldo_sesudah, keterangan
                )
                VALUES (%s, %s, NULL, 'topup', %s, %s, %s, %s)
                """,
                (
                    f"SLD-{uuid.uuid4().hex[:10].upper()}",
                    user_id,
                    jumlah,
                    saldo_sebelum,
                    saldo_sesudah,
                    keterangan,
                ),
            )
            return saldo_sesudah

    def potong_saldo(
        self,
        user_id: str,
        jumlah: float,
        order_id: str | None = None,
        keterangan: str = "Pembayaran pesanan",
    ) -> float:
        if jumlah <= 0:
            raise ValueError("Jumlah pembayaran harus lebih dari 0.")

        with DB.transaction() as (_, cursor):
            cursor.execute(
                "SELECT COALESCE(saldo, 0) AS saldo FROM users WHERE user_id = %s FOR UPDATE",
                (user_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"User '{user_id}' tidak ditemukan.")

            saldo_sebelum = float(row["saldo"] or 0)
            if saldo_sebelum < float(jumlah):
                raise ValueError("Saldo tidak mencukupi.")

            saldo_sesudah = saldo_sebelum - float(jumlah)

            cursor.execute(
                "UPDATE users SET saldo = %s WHERE user_id = %s",
                (saldo_sesudah, user_id),
            )
            cursor.execute(
                """
                INSERT INTO saldo_transactions (
                    transaction_id, user_id, order_id, tipe, jumlah,
                    saldo_sebelum, saldo_sesudah, keterangan
                )
                VALUES (%s, %s, %s, 'payment', %s, %s, %s, %s)
                """,
                (
                    f"SLD-{uuid.uuid4().hex[:10].upper()}",
                    user_id,
                    order_id,
                    jumlah,
                    saldo_sebelum,
                    saldo_sesudah,
                    keterangan,
                ),
            )
            return saldo_sesudah

    def ambil_riwayat_saldo(self, user_id: str, limit: int = 50) -> list[dict[str, Any]]:
        return DB.select(
            """
            SELECT transaction_id, user_id, order_id, tipe, jumlah,
                   saldo_sebelum, saldo_sesudah, keterangan, created_at
            FROM saldo_transactions
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT %s
            """,
            (user_id, limit),
        )
