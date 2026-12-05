"""CampusShare - mode web (Docker / navigateur)."""
import os

import flet as ft

from main import main as _main

if __name__ == "__main__":
    port = int(os.environ.get("CAMPUSSHARE_WEB_PORT", "8050"))
    ft.app(
        target=_main,
        view=ft.AppView.WEB_BROWSER,
        port=port,
    )
