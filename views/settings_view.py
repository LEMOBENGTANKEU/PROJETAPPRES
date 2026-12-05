"""Parametres CampusShare : connexion, reseau et apparence."""
import logging

import flet as ft
import theme
from compat import border_all, border_bottom, pad_all, pad_sym, notify
from services.backend_client import BackendApiError
from components.campusshare_ui import (
    build_card,
    build_info_tile,
    build_pill,
    build_section_title,
    build_status_dot,
)

logger = logging.getLogger(__name__)


def _identity_card(
    backend_client=None,
    sharing_service=None,
    node_name_ref=None,
    status_ref=None,
) -> ft.Control:
    if node_name_ref is None:
        node_name_ref = {"value": "?"}
    if status_ref is None:
        status_ref = {"value": "?"}

    def update_from_nodes(nodes):
        if nodes:
            node = nodes[0]
            node_name_ref["value"] = node.get("node_name", "?")
            status_ref["value"] = "Connecte"

    node_name_ref["value"] = "?"
    status_ref["value"] = "Non connecte"
    node_name = node_name_ref["value"]
    status = status_ref["value"]

    return build_card(
        ft.Column(
            spacing=16,
            controls=[
                build_section_title(ft.Icons.BADGE_OUTLINED, "Identite du noeud pair"),
                ft.Row(
                    spacing=12,
                    controls=[
                        build_info_tile("Nom du noeud", node_name),
                        build_info_tile("Statut", status),
                    ],
                ),
                ft.Row(
                    spacing=12,
                    controls=[
                        build_info_tile("LAN IP", "Chargement...", monospace=True),
                        build_info_tile("Port TCP", "Chargement...", monospace=True),
                    ],
                ),
                ft.Row(
                    spacing=12,
                    controls=[
                        build_info_tile("Plateforme", "DESKTOP"),
                        build_info_tile("Cle publique", "...", monospace=True),
                    ],
                ),
            ],
        )
    )


def _storage_card() -> ft.Control:
    return build_card(
        ft.Column(
            spacing=13,
            controls=[
                build_section_title(ft.Icons.STORAGE_OUTLINED, "Stockage local et cache"),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Cache local : 14,8 Go utilises sur 64 Go", size=12, color=theme.TEXT),
                        ft.Text("23 %", size=12, color=theme.PRIMARY, weight=ft.FontWeight.W_600),
                    ],
                ),
                ft.ProgressBar(
                    value=0.23,
                    color=theme.PRIMARY,
                    bgcolor="#E8EDF5",
                    bar_height=9,
                    border_radius=theme.CHIP_RADIUS,
                ),
                ft.Text(
                    "Les fichiers en cache restent disponibles pour les pairs du reseau local.",
                    size=11,
                    color=theme.TEXT_MUTED,
                ),
                ft.Container(
                    bgcolor=theme.SUCCESS_SOFT,
                    border=border_all(1, "#BBF0D6"),
                    border_radius=14,
                    padding=pad_sym(h=14, v=11),
                    content=ft.Row(
                        spacing=9,
                        controls=[
                            ft.Icon(ft.Icons.BOLT, size=17, color=theme.SUCCESS),
                            ft.Text(
                                "Reprise apres coupure : les blocs recus sont verifies et conserves.",
                                size=11,
                                color="#065F46",
                                expand=True,
                            ),
                        ],
                    ),
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        build_pill("Vider le cache partiel", ft.Icons.DELETE_SWEEP_OUTLINED),
                        build_pill("Re-indexer les fichiers locaux", ft.Icons.SYNC, color=theme.PRIMARY),
                    ],
                ),
            ],
        )
    )


def _network_card(
    backend_client=None,
    sharing_service=None,
    peers_ref=None,
) -> ft.Control:
    if peers_ref is None:
        peers_ref = {"items": []}

    peers = peers_ref.get("items", [])
    peer_rows = []
    for peer in peers:
        host = peer.get("node_name", "?")
        ip = peer.get("ip", peer.get("lan_ip", "?"))
        folder = "/" + (host or "shared").lower().replace(" ", "-")
        port = peer.get("service_port", peer.get("tcp_port", "?"))
        speed = "Local LAN"
        peer_rows.append(
            ft.Container(
                padding=pad_sym(h=14, v=12),
                border=border_bottom(1, theme.BORDER),
                content=ft.Row(
                    spacing=8,
                    controls=[
                        ft.Text(host, size=10, color=theme.TEXT, expand=3),
                        ft.Text(ip, size=10, font_family="monospace", color="#475569", expand=3),
                        ft.Text(folder, size=10, color="#334155", expand=3),
                        ft.Text(
                            speed,
                            size=10,
                            font_family="monospace",
                            color=theme.SUCCESS,
                            weight=ft.FontWeight.W_600,
                            expand=2,
                            text_align=ft.TextAlign.RIGHT,
                        ),
                    ],
                ),
            )
        )

    if not peer_rows:
        peer_rows.append(
            ft.Container(
                padding=pad_sym(h=14, v=12),
                content=ft.Text("Aucun pair detecte pour le moment.", size=10, color=theme.TEXT_MUTED),
            )
        )

    headings = ("Noeud", "IP locale", "Dossier partage", "Debit")
    return ft.Container(
        border=border_all(1, theme.BORDER),
        border_radius=14,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=ft.Column(
            spacing=0,
            controls=[
                ft.Container(
                    bgcolor="#F8FAFC",
                    padding=pad_sym(h=14, v=11),
                    border=border_bottom(1, theme.BORDER),
                    content=ft.Row(
                        spacing=8,
                        controls=[
                            ft.Text(label, size=10, color=theme.TEXT_MUTED, weight=ft.FontWeight.W_600, expand=width)
                            for label, width in zip(headings, (3, 3, 3, 2))
                        ],
                    ),
                ),
                *peer_rows,
            ],
        ),
    )


def build_settings_view(
    page: ft.Page,
    backend_client=None,
    on_connected=None,
    sharing_service=None,
    on_render=None,
) -> ft.Control:
    def on_theme_change(e):
        page.theme_mode = ft.ThemeMode.DARK if e.control.value else ft.ThemeMode.LIGHT
        page.update()
        notify(page, "Theme : " + ("Sombre" if e.control.value else "Clair"), kind="info")

    theme_switch = ft.Switch(
        label="Theme sombre",
        value=(page.theme_mode == ft.ThemeMode.DARK),
        on_change=on_theme_change,
    )

    server_url = ft.TextField(
        label="Adresse du serveur CampusShare",
        value=backend_client.base_url if backend_client else "http://127.0.0.1:8000",
        hint_text="http://192.168.1.10:8000",
        width=440,
    )
    username = ft.TextField(
        label="Nom d'utilisateur",
        width=280,
        autofill_hints=ft.AutofillHint.USERNAME,
    )
    password = ft.TextField(
        label="Mot de passe",
        password=True,
        can_reveal_password=True,
        width=280,
    )
    connection_status = ft.Text(
        "Connectez-vous pour charger le catalogue du campus.",
        size=12,
        color=theme.TEXT_MUTED,
    )

    node_name_ref = {"value": "?"}
    status_ref = {"value": "Non connecte"}
    peers_ref = {"items": []}

    async def on_connect(_e):
        if backend_client is None:
            notify(page, "Le client du serveur n'est pas configure.", kind="error")
            return
        connect_button.disabled = True
        connection_status.value = "Connexion au serveur..."
        connection_status.color = theme.TEXT_MUTED
        page.update()
        try:
            backend_client.set_base_url(server_url.value or "")
            await backend_client.login(username.value or "", password.value or "")
        except (BackendApiError, ValueError) as exc:
            connection_status.value = str(exc)
            connection_status.color = theme.ERROR
            notify(page, str(exc), kind="error")
        else:
            connection_status.value = f"Connecte a {backend_client.base_url}"
            connection_status.color = theme.SUCCESS
            password.value = ""
            notify(page, "Connexion reussie au serveur CampusShare.", kind="success")
            node_name_ref["value"] = username.value or "utilisateur"
            status_ref["value"] = "Connecte"
            if sharing_service is not None:
                try:
                    restored = await sharing_service.restore_consented_shares()
                    if restored:
                        notify(
                            page,
                            f"{restored} ressource(s) partagee(s) automatiquement.",
                            kind="success",
                        )
                except (BackendApiError, OSError, ValueError, TypeError, KeyError) as exc:
                    logger.exception("Impossible de restaurer les partages consentis.")
                    notify(
                        page,
                        f"Partage automatique indisponible : {exc}",
                        kind="warning",
                    )
            if on_connected is not None:
                on_connected()
            if callable(on_render):
                try:
                    on_render()
                except Exception:
                    logger.exception("Erreur lors du re-render apres connexion.")
        finally:
            connect_button.disabled = False
            page.update()

    connect_button = ft.Button(
        "Se connecter",
        icon=ft.Icons.LAN,
        on_click=on_connect,
    )

    def close_about(dlg):
        dlg.open = False
        page.update()

    def on_about(_e):
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("A propos de CampusShare"),
            content=ft.Column(
                tight=True,
                spacing=10,
                controls=[
                    ft.Text(f"{theme.APP_NAME} v{theme.APP_VERSION}", weight=ft.FontWeight.BOLD),
                    ft.Text("Partage de ressources academiques en pair a pair sur le reseau local (LAN)."),
                    ft.Text("Concu pour l'UY1 - Amphi 250.", size=12, color=theme.TEXT_MUTED),
                ],
            ),
            actions=[
                ft.TextButton("Fermer", on_click=lambda _e: close_about(dlg)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.dialog = dlg
        dlg.open = True
        page.update()

    peers_text = ft.Text(
        "La decouverte UDP demarre lorsque le partage P2P est actif.",
        size=12,
        color=theme.TEXT_MUTED,
        selectable=True,
    )

    def refresh_peers(_e=None):
        if sharing_service is None or not hasattr(sharing_service, "discovered_peers"):
            peers_text.value = "Service de decouverte indisponible."
            peers_text.color = theme.TEXT_MUTED
        else:
            peers = sharing_service.discovered_peers()
            peers_ref["items"] = list(peers.values()) if peers else []
            if peers:
                lines = []
                for peer in peers:
                    lines.append(
                        f"- {peer.get('node_name', '?')} @ {peer.get('ip', '?')}:{peer.get('service_port', '?')}"
                    )
                peers_text.value = "\n".join(lines)
                peers_text.color = theme.SUCCESS
            else:
                peers_text.value = (
                    "Aucun pair decouvert pour le moment. Lancez un partage ou verifiez le reseau LAN/UDP."
                )
                peers_text.color = theme.TEXT_MUTED
        page.update()

    def refresh_identity(_e=None):
        node_name_ref["value"] = username.value or "utilisateur"
        status_ref["value"] = "Connecte" if backend_client.is_authenticated else "Non connecte"
        if callable(on_render):
            try:
                on_render()
            except Exception:
                pass

    appearance = build_card(
        ft.Column(
            spacing=13,
            controls=[
                build_section_title(ft.Icons.BRIGHTNESS_6, "Apparence"),
                theme_switch,
            ],
        )
    )
    about = build_card(
        ft.Column(
            spacing=12,
            controls=[
                build_section_title(ft.Icons.INFO_OUTLINE, "A propos"),
                ft.Text(
                    f"{theme.APP_NAME} v{theme.APP_VERSION} · partage de ressources academiques en pair a pair sur le reseau local.",
                    size=12,
                    color=theme.TEXT_MUTED,
                ),
                ft.Container(
                    bgcolor="#F8FAFC",
                    border_radius=10,
                    padding=pad_all(12),
                    ink=True,
                    on_click=on_about,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text("Version et licences", size=12, weight=ft.FontWeight.W_600, color=theme.PRIMARY),
                            ft.Icon(ft.Icons.ARROW_FORWARD_IOS, size=13, color=theme.TEXT_LIGHT),
                        ],
                    ),
                ),
            ],
        )
    )

    return ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=16,
        controls=[
            ft.Column(
                spacing=4,
                controls=[
                    ft.Text("Parametres et reseau", size=24, weight=ft.FontWeight.BOLD, color=theme.TEXT),
                    ft.Text(
                        "Configurez le serveur, la decouverte locale, le cache et l'apparence.",
                        size=12,
                        color=theme.TEXT_MUTED,
                    ),
                ],
            ),
            ft.Container(
                bgcolor=theme.BG_CARD,
                border_radius=theme.CARD_RADIUS,
                padding=pad_all(20),
                content=ft.Column(
                    spacing=12,
                    controls=[
                        ft.Row(
                            spacing=10,
                            controls=[
                                ft.Icon(ft.Icons.LAN, color=theme.TEXT_MUTED, size=20),
                                ft.Text(
                                    "Connexion au serveur du campus",
                                    size=15,
                                    weight=ft.FontWeight.W_700,
                                    color=theme.TEXT,
                                ),
                            ],
                        ),
                        ft.Text(
                            "L'adresse doit pointer vers le serveur Django du meme reseau local.",
                            size=12,
                            color=theme.TEXT_MUTED,
                        ),
                        server_url,
                        username,
                        password,
                        ft.Row(
                            controls=[connect_button, connection_status],
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                    ],
                ),
            ),
            ft.Container(
                bgcolor=theme.BG_CARD,
                border_radius=theme.CARD_RADIUS,
                padding=pad_all(20),
                content=ft.Column(
                    spacing=12,
                    controls=[
                        ft.Row(
                            spacing=10,
                            controls=[
                                ft.Icon(ft.Icons.WIFI_TETHERING, color=theme.TEXT_MUTED, size=20),
                                ft.Text(
                                    "Decouverte des pairs (UDP LAN)",
                                    size=15,
                                    weight=ft.FontWeight.W_700,
                                    color=theme.TEXT,
                                ),
                            ],
                        ),
                        ft.Text(
                            "Affiche les pairs CampusShare detectes par beacon UDP sur le reseau local.",
                            size=12,
                            color=theme.TEXT_MUTED,
                        ),
                        ft.OutlinedButton("Actualiser les pairs", icon=ft.Icons.REFRESH, on_click=refresh_peers),
                        peers_text,
                    ],
                ),
            ),
            _identity_card(
                backend_client=backend_client,
                sharing_service=sharing_service,
                node_name_ref=node_name_ref,
                status_ref=status_ref,
            ),
            _storage_card(),
            _network_card(backend_client=backend_client, sharing_service=sharing_service, peers_ref=peers_ref),
            appearance,
            about,
            ft.Container(height=12),
        ],
    )
