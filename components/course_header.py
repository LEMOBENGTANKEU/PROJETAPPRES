"""En-tete de l'ecran cours : titre, badge de statistiques, bouton de partage."""
import flet as ft
import theme
from compat import pad_sym, pad_all, border_all
from views.publish_dialog import open_publish_dialog


def build_course_header(page: ft.Page, backend_client=None, sharing_service=None) -> ft.Control:
    def on_share(e):
        if backend_client is None or not backend_client.is_authenticated:
            from compat import notify
            notify(page, "Connectez-vous au serveur avant de partager.", "warning")
            return
        if hasattr(page, "run_task"):
            page.run_task(open_publish_dialog, page, backend_client, sharing_service)
        else:
            import asyncio
            asyncio.get_running_loop().create_task(
                open_publish_dialog(page, backend_client, sharing_service)
            )

    def get_stats_text():
        if not backend_client or not backend_client.is_authenticated:
            return "Mode demonstration - connectez-vous pour charger le catalogue"
        try:
            import asyncio
            loop = asyncio.get_running_loop()
            resources = []

            async def _fetch():
                nonlocal resources
                resources = await backend_client.list_resources()
                return resources

            future = asyncio.run_coroutine_threadsafe(_fetch(), loop)
            resources = future.result(timeout=10)
            count = len(resources) if resources else 0
            return f"{count} ressource(s) du catalogue campus"
        except Exception:
            return "Connexion etablie - chargement en cours..."

    stats_text = get_stats_text()
    docs_badge = ft.Container(
        bgcolor="#EFF6FF",
        border=border_all(1, "#BFDBFE"),
        border_radius=12,
        padding=pad_sym(h=10, v=4),
        content=ft.Text(stats_text, size=9, color=theme.PRIMARY_DARK,
                        weight=ft.FontWeight.W_600),
    )

    share_button = ft.Container(
        bgcolor=theme.PRIMARY,
        border_radius=theme.BUTTON_RADIUS,
        padding=pad_sym(h=16, v=12),
        ink=True,
        on_click=on_share,
        content=ft.Row(
            spacing=8,
            tight=True,
            controls=[
                ft.Icon(ft.Icons.ADD_CIRCLE_OUTLINE, size=18, color="#FFFFFF"),
                ft.Text("Partager sur le LAN", size=11, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
            ],
        ),
    )

    left = ft.Column(
        spacing=6,
        expand=True,
        controls=[
            ft.Row(
                wrap=True,
                spacing=10,
                run_spacing=4,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text("Depot de cours & TP", size=18, weight=ft.FontWeight.BOLD, color=theme.TEXT),
                    docs_badge,
                ],
            ),
            ft.Text(
                "Stockage LAN descentralise sans quota Internet - "
                "Cache anti-coupure (Anti-Blackout).",
                size=11,
                color=theme.TEXT_MUTED,
            ),
        ],
    )

    return ft.Container(
        bgcolor=theme.BG_CARD,
        border=border_all(1, theme.BORDER),
        border_radius=theme.CARD_RADIUS,
        padding=pad_all(18),
        content=ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[left, share_button],
        ),
    )