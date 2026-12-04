"""Reusable visual primitives for the CampusShare feature screens."""
import flet as ft
import theme
from compat import border_all, pad_sym


def build_card(content: ft.Control, padding: int = 20) -> ft.Control:
    return ft.Container(
        bgcolor=theme.BG_CARD,
        border=border_all(1, theme.BORDER),
        border_radius=theme.CARD_RADIUS,
        padding=padding,
        shadow=ft.BoxShadow(
            blur_radius=22,
            color=ft.Colors.with_opacity(0.06, theme.TEXT),
            offset=ft.Offset(0, 7),
        ),
        content=content,
    )


def build_section_title(icon, title: str) -> ft.Control:
    return ft.Row(
        spacing=10,
        controls=[
            ft.Icon(icon, size=20, color=theme.PRIMARY),
            ft.Text(title, size=16, weight=ft.FontWeight.W_600, color=theme.TEXT),
        ],
    )


def build_info_tile(
    label: str,
    value: str,
    *,
    monospace: bool = False,
    color: str = theme.TEXT,
) -> ft.Control:
    return ft.Container(
        expand=True,
        bgcolor="#F8FAFC",
        border=border_all(1, theme.BORDER),
        border_radius=14,
        padding=pad_sym(h=16, v=13),
        content=ft.Column(
            spacing=6,
            controls=[
                ft.Text(label, size=11, color=theme.TEXT_MUTED),
                ft.Text(
                    value,
                    size=14 if not monospace else 13,
                    weight=ft.FontWeight.W_600,
                    color=color,
                    font_family="monospace" if monospace else None,
                    overflow=ft.TextOverflow.ELLIPSIS,
                    max_lines=1,
                ),
            ],
        ),
    )


def build_pill(
    label: str,
    icon=None,
    *,
    bgcolor: str = "#F8FAFC",
    color: str = theme.TEXT,
    border_color: str = theme.BORDER,
    on_click=None,
    size: int = 11,
) -> ft.Control:
    controls = []
    if icon is not None:
        controls.append(ft.Icon(icon, size=14, color=color))
    controls.append(ft.Text(label, size=size, color=color, weight=ft.FontWeight.W_500))
    return ft.Container(
        bgcolor=bgcolor,
        border=border_all(1, border_color) if border_color else None,
        border_radius=theme.CHIP_RADIUS,
        padding=pad_sym(h=12, v=7),
        ink=on_click is not None,
        on_click=on_click,
        content=ft.Row(controls, spacing=7, tight=True),
    )


def build_status_dot(color: str = theme.SUCCESS, size: int = 9) -> ft.Control:
    return ft.Container(
        width=size,
        height=size,
        bgcolor=color,
        border_radius=size,
    )
