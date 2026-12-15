class CustomerNavigation:
    """Pengelola perpindahan antarhalaman Customer dan visibilitas navigasi bawah."""

    BOTTOM_NAV_PAGES = {"catalog", "order_history", "cart", "profile"}

    def __init__(self, shell):
        self.shell = shell
        self._history: list[tuple[str, dict]] = []
        self._current: tuple[str, dict] | None = None

    def navigate(self, page_key: str, _from_back: bool = False, **kwargs):
        if page_key not in self.shell.pages:
            return

        if not _from_back and self._current is not None:
            if self._current[0] != page_key or self._current[1] != kwargs:
                self._history.append(self._current)

        self._current = (page_key, kwargs)
        page = self.shell.pages[page_key]
        page.tkraise()
        if hasattr(page, "refresh"):
            page.refresh(**kwargs)

        show_nav = page_key in self.BOTTOM_NAV_PAGES
        self.shell.set_bottom_nav_visible(show_nav)
        if show_nav:
            self.shell.bottom_nav.set_active(page_key)

    def go_back(self):
        if self._history:
            prev_key, prev_kwargs = self._history.pop()
            self.navigate(prev_key, _from_back=True, **prev_kwargs)
        else:
            self.navigate("catalog", _from_back=True)

    def reset_to_home(self):
        self._history.clear()
        self.navigate("catalog", _from_back=True)
