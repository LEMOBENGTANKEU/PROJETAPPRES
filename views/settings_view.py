"""Paramètres visuels et aperçu des réglages réseau CampusShare."""
import flet as ft
import theme
from compat import border_all, border_bottom, pad_all, pad_sym, notify
from components.campusshare_ui import (
    build_card,
    build_info_tile,
    build_pill,
    build_section_title,
    build_status_dot,
)


_PEERS = (
    ("Prof_Vance_Host", "192.168.1.10", "/courses/se-l3", "54,8 Mo/s"),
    ("SarahT_MacBook", "192.168.1.18", "/public_td", "49,1 Mo/s"),
    ("AlexChen_ThinkPad", "192.168.1.24", "/docker_tp", "47,4 Mo/s"),
)


def _identity_card() -> ft.Control:
    return build_card(
        ft.Column(
            spacing=16,
            controls=[
                build_section_title(ft.Icons.BADGE_OUTLINED, "Identité du nœud pair"),
                ft.Row(
                    spacing=12,
                    controls=[
                        build_info_tile("Nom étudiant", "Alexandre Dumas"),
                        build_info_tile("Matricule / badge", "STU-2024-8891 · vérifié"),
                    ],
                ),
                ft.Row(
                    spacing=12,
                    controls=[
                        build_info_tile("Département", "Informatique · Génie logiciel"),
                        build_info_tile("IP locale et port", "192.168.1.42 : 8089/tcp", monospace=True),
                    ],
                ),
                ft.Divider(height=1, color=theme.BORDER),
                ft.Row(
                    spacing=8,
                    controls=[
                        build_status_dot(),
                        ft.Text("Nœud actif · Seeder et relais LAN", size=11, color=theme.TEXT_MUTED),
                        ft.Container(expand=True),
                        ft.Text("Modifier l’alias", size=11, color=theme.PRIMARY, weight=ft.FontWeight.W_600),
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
                        ft.Text("Cache local : 14,8 Go utilisés sur 64 Go", size=12, color=theme.TEXT),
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
                    "Les fichiers en cache restent disponibles pour les pairs du réseau local.",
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
                                "Reprise après coupure : les blocs reçus sont vérifiés et conservés.",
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
                        build_pill("Ré-indexer les fichiers locaux", ft.Icons.SYNC, color=theme.PRIMARY),
                    ],
                ),
            ],
        )
    )


def _peer_table() -> ft.Control:
    def peer_row(peer, last=False):
        host, ip, folder, speed = peer
        return ft.Container(
            padding=pad_sym(h=14, v=12),
            border=None if last else border_bottom(1, theme.BORDER),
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

    headings = ("Nœud", "IP locale", "Dossier partagé", "Débit")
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
                *[peer_row(peer, index == len(_PEERS) - 1) for index, peer in enumerate(_PEERS)],
            ],
        ),
    )


def _network_card() -> ft.Control:
    return build_card(
        ft.Column(
            spacing=15,
            controls=[
                build_section_title(ft.Icons.ROUTER_OUTLINED, "Diagnostic réseau et topologie"),
                ft.Row(
                    spacing=10,
                    controls=[
                        build_info_tile("Serveur TCP local", "Actif · lié", color=theme.SUCCESS),
                        build_info_tile("Passerelle Internet", "Hors ligne · mesh local"),
                        build_info_tile("Découverte des pairs", "mDNS / broadcast", color=theme.PRIMARY),
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Nœuds détectés sur le réseau", size=12, weight=ft.FontWeight.W_600, color=theme.TEXT),
                        build_pill("Données de démonstration", bgcolor=theme.WARNING_SOFT, color=theme.WARNING, border_color=theme.WARNING_SOFT, size=10),
                    ],
                ),
                _peer_table(),
            ],
        )
    )


def build_settings_view(page: ft.Page) -> ft.Control:
    def on_theme_change(e):
        page.theme_mode = ft.ThemeMode.DARK if e.control.value else ft.ThemeMode.LIGHT
        page.update()
        notify(page, "Thème : " + ("Sombre" if e.control.value else "Clair"), kind="info")

    theme_switch = ft.Switch(
        label="Theme sombre",
        value=(page.theme_mode == ft.ThemeMode.DARK),
        on_change=on_theme_change,
    )

    def close_about(dlg):
        dlg.open = False
        page.update()

    def on_about(e):
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("A propos de CampusShare"),
            content=ft.Column(
                tight=True,
                spacing=10,
                controls=[
                    ft.Text(f"{theme.APP_NAME} v{theme.APP_VERSION}", weight=ft.FontWeight.BOLD),
                    ft.Text("Partage de ressources academiques en pair a pair sur le reseau local (LAN)."),
                    ft.Text("Conçu pour l'UY1 - Amphi 250.", size=12, color=theme.TEXT_MUTED),
                ],
            ),
            actions=[
                ft.TextButton("Fermer", on_click=lambda e: close_about(dlg)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.open(dlg)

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
                build_section_title(ft.Icons.INFO_OUTLINE, "À propos"),
                ft.Text(
                    f"{theme.APP_NAME} v{theme.APP_VERSION} · partage de ressources académiques en pair à pair sur le réseau local.",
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
                    ft.Text("Paramètres et réseau", size=24, weight=ft.FontWeight.BOLD, color=theme.TEXT),
                    ft.Text(
                        "Gérez votre identité locale, le cache et les pairs détectés sur le mesh.",
                        size=12,
                        color=theme.TEXT_MUTED,
                    ),
                ],
            ),
            _identity_card(),
            _storage_card(),
            _network_card(),
            appearance,
            about,
            ft.Container(height=12),
        ],
    )