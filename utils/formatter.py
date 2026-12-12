from datetime import datetime


def format_rupiah(nominal: int | float | str) -> str:
    try:
        nilai = int(round(float(nominal)))
    except (TypeError, ValueError):
        nilai = 0
    prefix = "-" if nilai < 0 else ""
    return f"{prefix}Rp {abs(nilai):,}".replace(",", ".")


def format_tanggal_id(dt: datetime | str | None = None) -> str:
    bulan = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
        5: "Mei", 6: "Jun", 7: "Jul", 8: "Agu",
        9: "Sep", 10: "Okt", 11: "Nov", 12: "Des",
    }
    if dt is None:
        dt = datetime.now()
    elif isinstance(dt, str):
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d %b %Y, %H:%M"):
            try:
                dt = datetime.strptime(dt, fmt)
                break
            except ValueError:
                continue
        else:
            return dt
    return f"{dt.day:02d} {bulan.get(dt.month, 'Jan')} {dt.year}, {dt.hour:02d}:{dt.minute:02d}"
