# Moritz Add-on Menu Point

This add-on exists only to create one shared top-level menu for your Anki add-ons:

- a `Moritz Add-ons` menu in Anki's main window
- a `Moritz Add-ons` menu in each Browser window

Other add-ons can then attach their own actions to the same shared menu instead of each creating separate top-level entries.

## What This Add-on Exposes

On load, the add-on attaches a small API object to `mw`:

```python
api = getattr(mw, "moritz_addon_menu_point", None)
```

That API provides:

- `api.get_main_menu()`
- `api.get_browser_menu(browser)`
- `api.add_main_action(...)`
- `api.add_browser_action(...)`

## Example Usage In Another Add-on

```python
from aqt import mw
from aqt.qt import QAction


def register_menu() -> None:
    api = getattr(mw, "moritz_addon_menu_point", None)
    if api is None:
        return

    api.add_main_action(
        "My Add-on",
        open_dialog,
        tooltip="Open My Add-on from the shared Moritz menu.",
    )
```

For a Browser action:

```python
from aqt import gui_hooks, mw


def register_browser_menu() -> None:
    def on_browser_init(browser) -> None:
        api = getattr(mw, "moritz_addon_menu_point", None)
        if api is None:
            return
        api.add_browser_action(browser, "My Browser Action", lambda: run_for_browser(browser))

    gui_hooks.browser_menus_did_init.append(on_browser_init)
```

## Development Notes

- Anki loads this add-on from [`__init__.py`](./__init__.py).
- The shared menu logic lives in [`addon.py`](./addon.py).
- The menu is inserted before `Help` when possible.
- Existing shared-menu actions are preserved; this add-on only creates the menu container.

## Packaging

The provided VS Code task creates a `.ankiaddon` archive named after the repository folder.

## Docs

- Overview: [`docs/README.md`](./docs/README.md)
- Architecture notes: [`docs/architecture/overview.md`](./docs/architecture/overview.md)
- Release text draft: [`docs/release-description.md`](./docs/release-description.md)
