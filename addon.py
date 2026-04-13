from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from aqt import gui_hooks, mw
from aqt.browser import Browser
from aqt.qt import QAction, QKeySequence, QMenu, QWidget

MAIN_WINDOW_ATTRIBUTE = "moritz_addon_menu_point"
MENU_TITLE = "Moritz Add-ons"

ActionCallback = Callable[[], None]


@dataclass(slots=True)
class AddonMenuPointAPI:
    """Shared helpers other add-ons can use to register menu actions."""

    menu_title: str = MENU_TITLE

    def get_main_menu(self) -> QMenu | None:
        if mw is None:
            return None
        menu_bar = mw.menuBar()
        if menu_bar is None:
            return None
        return _ensure_menu(menu_bar, self.menu_title, mw)

    def get_browser_menu(self, browser: Browser) -> QMenu | None:
        menu_bar = browser.menuBar() if hasattr(browser, "menuBar") else None
        if menu_bar is None:
            return None
        return _ensure_menu(menu_bar, self.menu_title, browser)

    def add_main_action(
        self,
        label: str,
        callback: ActionCallback,
        *,
        tooltip: str | None = None,
        shortcut: str | None = None,
    ) -> QAction | None:
        menu = self.get_main_menu()
        if menu is None or mw is None:
            return None
        return _add_action(menu, label, callback, mw, tooltip=tooltip, shortcut=shortcut)

    def add_browser_action(
        self,
        browser: Browser,
        label: str,
        callback: ActionCallback,
        *,
        tooltip: str | None = None,
        shortcut: str | None = None,
    ) -> QAction | None:
        menu = self.get_browser_menu(browser)
        if menu is None:
            return None
        return _add_action(menu, label, callback, browser, tooltip=tooltip, shortcut=shortcut)


def register() -> None:
    api = AddonMenuPointAPI(menu_title=_load_menu_title())
    if mw is not None:
        setattr(mw, MAIN_WINDOW_ATTRIBUTE, api)
        api.get_main_menu()
    if hasattr(gui_hooks, "browser_menus_did_init"):
        gui_hooks.browser_menus_did_init.append(_on_browser_menu_init)
    elif hasattr(gui_hooks, "browser_will_show"):
        gui_hooks.browser_will_show.append(_on_browser_menu_init)


def _on_browser_menu_init(browser: Browser) -> None:
    api = _get_api()
    if api is not None:
        api.get_browser_menu(browser)


def get_api() -> AddonMenuPointAPI | None:
    return _get_api()


def _get_api() -> AddonMenuPointAPI | None:
    if mw is None:
        return None
    api = getattr(mw, MAIN_WINDOW_ATTRIBUTE, None)
    if isinstance(api, AddonMenuPointAPI):
        return api
    return None


def _add_action(
    menu: QMenu,
    label: str,
    callback: ActionCallback,
    parent: QWidget,
    *,
    tooltip: str | None = None,
    shortcut: str | None = None,
) -> QAction:
    action = QAction(label, parent)
    if tooltip:
        action.setToolTip(tooltip)
        action.setStatusTip(tooltip)
    if shortcut:
        action.setShortcut(QKeySequence(shortcut))
    action.triggered.connect(callback)
    menu.addAction(action)
    return action


def _ensure_menu(menu_bar: Any, title: str, parent: QWidget) -> QMenu:
    existing = _find_menu(menu_bar, title)
    if existing is not None:
        return existing
    menu = QMenu(title, parent)
    _insert_before_help(menu_bar, menu)
    return menu


def _find_menu(menu_bar: Any, title: str) -> QMenu | None:
    for action in menu_bar.actions():
        menu = action.menu()
        if menu is not None and menu.title() == title:
            return menu
    return None


def _insert_before_help(menu_bar: Any, menu: QMenu) -> None:
    help_action = None
    for action in menu_bar.actions():
        current_menu = action.menu()
        current_title = current_menu.title() if current_menu is not None else action.text()
        if current_title.replace("&", "") == "Help":
            help_action = action
            break
    if help_action is not None:
        menu_bar.insertMenu(help_action, menu)
        return
    menu_bar.addMenu(menu)


def _load_menu_title() -> str:
    if mw is None:
        return MENU_TITLE
    config = mw.addonManager.getConfig(__name__) or {}
    menu_title = config.get("menu_title")
    if isinstance(menu_title, str) and menu_title.strip():
        return menu_title.strip()
    return MENU_TITLE
