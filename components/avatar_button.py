"""Bouton avatar utilisateur avec menu de profil."""
import flet as ft
import theme
from compat import pad_sym, notify


def build_avatar_button(page: ft.Page, backend_client=None, sharing_service=None, on_navigate=None) -> ft.Control:
    username = "?"
    user_label = "Non connecte"
    if backend_client and backend_client.is_authenticated:
        try:
            import asyncio
            loop = asyncio.get_running_loop()
            profile = None

            async def _fetch():
                nonlocal profile
                profile = await backend_client.list_nodes()
                return profile

            future = asyncio.run_coroutine_threadsafe(_fetch(), loop)
            profile = future.result(timeout=5)
            if profile:
                username = profile[0].get("node_name", "?")
                user_label = f"{username} · Connecte"
            else:
                user_label = "Connecte"
        except Exception:
            user_label = "Connecte"

    initials = "".join(c.upper() for c in username[:2]) if username != "?" else "??"

    def on_profile(e):
        _close_menu(page, e.control)
        if backend_client and backend_client.is_authenticated:
            notify(page, f"Profil : {username} - Connecte au serveur", kind="info")
        else:
            notify(page, "Profil : Non connecte - Connectez-vous dans Parametres", kind="warning")

    def on_settings(e):
        _close_menu(page, e.control)
        if callable(on_navigate):
            on_navigate("settings")

    def on_logout(e):
        _close_menu(page, e.control)
        if backend_client:
            backend_client.access_token = None
            backend_client.refresh_token = None
        notify(page, "Deconnexion reussie", kind="success")
        if callable(on_navigate):
            on_navigate("settings")

    def _close_menu(page, menu):
        try:
            menu.open = False
            page.update()
        except Exception:
            pass

    avatar = ft.Container(
        width=34,
        height=34,
        bgcolor=theme.PRIMARY,
        border_radius=17,
        alignment=ft.Alignment(0, 0),
        content=ft.Text(initials, size=11, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
    )
    status_dot = ft.Container(
        width=10,
        height=10,
        bgcolor=theme.SUCCESS if backend_client and backend_client.is_authenticated else theme.TEXT_MUTED,
        border_radius=5,
        right=0,
        bottom=0,
        border=ft.Border(
            top=ft.BorderSide(2, "#FFFFFF"),
            right=ft.BorderSide(2, "#FFFFFF"),
            bottom=ft.BorderSide(2, "#FFFFFF"),
            left=ft.BorderSide(2, "#FFFFFF"),
        ),
    )
    header = ft.Container(
        border_radius=10,
        padding=pad_sym(h=8, v=4),
        content=ft.Row(
            spacing=8,
            tight=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    spacing=0,
                    horizontal_alignment=ft.CrossAxisAlignment.END,
                    controls=[
                        ft.Text(username, size=11, weight=ft.FontWeight.BOLD, color=theme.TEXT),
                        ft.Row(
                            spacing=4,
                            tight=True,
                            controls=[
                                ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE if backend_client and backend_client.is_authenticated else ft.Icons.CANCEL_OUTLINED, size=10, color=theme.SUCCESS if backend_client and backend_client.is_authenticated else theme.TEXT_MUTED),
                                ft.Text(user_label, size=9, color=theme.SUCCESS if backend_client and backend_client.is_authenticated else theme.TEXT_MUTED),
                            ],
                        ),
                    ],
                ),
                ft.Stack(width=34, height=34, controls=[avatar, status_dot]),
            ],
        ),
    )

    return ft.PopupMenuButton(
        content=header,
        items=[
            ft.PopupMenuItem(content=ft.Text("Mon profil"), icon=ft.Icons.PERSON, on_click=on_profile),
            ft.PopupMenuItem(content=ft.Text("Parametres"), icon=ft.Icons.SETTINGS, on_click=on_settings),
            ft.PopupMenuItem(),
            ft.PopupMenuItem(content=ft.Text("Deconnexion"), icon=ft.Icons.LOGOUT, on_click=on_logout),
        ],
    )