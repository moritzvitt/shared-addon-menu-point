# Architecture Overview

This add-on is intentionally small. Its only job is to create a shared top-level menu in:

- Anki's main window
- each Browser window

## Runtime Flow

1. Anki loads [`__init__.py`](../../__init__.py), which calls `register()` from [`addon.py`](../../addon.py).
2. `register()` creates an `AddonMenuPointAPI` instance and stores it on `mw` as `mw.moritz_addon_menu_point`.
3. The add-on ensures the main-window top-level menu exists immediately.
4. A Browser hook ensures the same titled top-level menu exists whenever a Browser window opens.

## Shared API

Other add-ons are expected to access the shared menu through `mw.moritz_addon_menu_point`.

Available helpers:

- `get_main_menu()`
- `get_browser_menu(browser)`
- `add_main_action(label, callback, tooltip=None, shortcut=None)`
- `add_browser_action(browser, label, callback, tooltip=None, shortcut=None)`

## Menu Behavior

- The menu title comes from [`config.json`](../../config.json).
- The menu is inserted before `Help` when possible.
- If the menu already exists, it is reused rather than recreated.
- This add-on does not add feature actions itself; it only provides the shared container.
