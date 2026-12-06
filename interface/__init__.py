__all__ = [
    "COLORS",
    "format_rupiah",
    "BackendBridge",
]


def __getattr__(name):
    if name in ("COLORS", "format_rupiah"):
        from interface.theme import COLORS, format_rupiah
        return COLORS if name == "COLORS" else format_rupiah
    if name == "BackendBridge":
        from interface.bridge import BackendBridge
        return BackendBridge
    raise AttributeError(f"module 'interface' has no attribute {name!r}")
