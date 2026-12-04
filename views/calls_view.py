"""Vue d'aperçu des appels locaux et de signalisation via API REST."""
import asyncio
import json
import logging

import flet as ft
import theme
from compat import border_all, border_bottom, notify, pad_all, pad_sym
from components.campusshare_ui import build_card, build_pill, build_status_dot
from services.backend_client import BackendApiError

logger = logging.getLogger(__name__)

_DARK = "#0B1220"
_BLUE_LIGHT = "#60A5FA"
_CODE_COLORS = {
    "keyword": "#C084FC",
    "type": "#60A5FA",
    "function": "#FACC15",
    "string": "#34D399",
    "comment": "#64748B",
    "text": "#E2E8F0",
}


def _code_line(*parts) -> ft.Control:
    return ft.Text(
        spans=[
            ft.TextSpan(text, ft.TextStyle(color=_CODE_COLORS[color]))
            for text, color in parts
        ],
        font_family="monospace",
        size=12,
        no_wrap=True,
    )


def _participant(name, initials, avatar_bg, avatar_fg, status, status_icon, status_color, detail, you=False):
    return ft.Container(
        bgcolor="#F5F9FF" if you else theme.BG_CARD,
        border=border_all(1, "#D6E4FF" if you else theme.BORDER),
        border_radius=16,
        padding=pad_sym(h=14, v=13),
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            name,
                            size=12,
                            weight=ft.FontWeight.W_600,
                            color=theme.PRIMARY if you else theme.TEXT,
                            expand=True,
                        ),
                        build_pill(
                            "You",
                            bgcolor=theme.PRIMARY_SOFT,
                            color=theme.PRIMARY,
                            border_color=theme.PRIMARY_SOFT,
                            size=10,
                        )
                        if you
                        else build_status_dot(),
                    ],
                ),
                ft.Container(
                    width=52,
                    height=52,
                    bgcolor=avatar_bg,
                    border_radius=26,
                    alignment=ft.Alignment(0, 0),
                    content=ft.Text(
                        initials,
                        size=17,
                        weight=ft.FontWeight.W_700,
                        color=avatar_fg,
                    ),
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=5,
                            controls=[
                                ft.Icon(status_icon, size=13, color=status_color),
                                ft.Text(status, size=10, color=status_color),
                            ],
                        ),
                        ft.Text(detail, size=9, color=theme.TEXT_MUTED),
                    ],
                ),
            ],
        ),
    )


def _screen_share_preview() -> ft.Control:
    code = ft.Column(
        spacing=5,
        controls=[
            _code_line(("// local_p2p_socket.c - amphi mesh preview", "comment")),
            _code_line(("#include ", "keyword"), ("<sys/socket.h>", "string")),
            _code_line(("#include ", "keyword"), ("<netinet/in.h>", "string")),
            ft.Container(height=5),
            _code_line(("int ", "type"), ("start_mesh_listener", "function"), ("(int port) {", "text")),
            _code_line(("    int ", "type"), ("opt = 1;", "text")),
            _code_line(("    struct ", "type"), ("sockaddr_in address;", "text")),
            _code_line(("    setsockopt", "function"), ("(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));", "text")),
            _code_line(("    // local Wi-Fi peer listener", "comment")),
            _code_line(("    printf", "function"), ('("[NODE] Listening on port %d\\\\n", port);', "string")),
            _code_line(("}", "text")),
        ],
    )

    return ft.Container(
        expand=True,
        bgcolor=_DARK,
        border_radius=theme.CARD_RADIUS,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        shadow=ft.BoxShadow(
            blur_radius=22,
            color=ft.Colors.with_opacity(0.08, theme.TEXT),
            offset=ft.Offset(0, 7),
        ),
        content=ft.Column(
            spacing=0,
            controls=[
                ft.Container(
                    padding=pad_sym(h=18, v=14),
                    border=border_bottom(1, "#17223A"),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Icon(ft.Icons.SCREEN_SHARE_OUTLINED, size=16, color=_BLUE_LIGHT),
                                    ft.Text("Partage d’écran — aperçu de démonstration", size=11, color="#FFFFFF", expand=True),
                                ],
                            ),
                            build_pill(
                                "APERÇU",
                                bgcolor="#263449",
                                color="#BFDBFE",
                                border_color="#263449",
                                size=9,
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    expand=True,
                    padding=pad_sym(h=20, v=20),
                    content=ft.Row(
                        scroll=ft.ScrollMode.AUTO,
                        controls=[code],
                    ),
                ),
                ft.Container(
                    padding=pad_sym(h=16, v=12),
                    content=build_pill(
                        "Prof. K. Vance",
                        ft.Icons.MIC,
                        bgcolor="#182235",
                        color="#FFFFFF",
                        border_color="#182235",
                    ),
                ),
            ],
        ),
    )


def _call_controls() -> ft.Control:
    controls = [
        (ft.Icons.MIC_NONE_OUTLINED, "#F1F5F9", "#334155"),
        (ft.Icons.VIDEOCAM_OUTLINED, "#F1F5F9", "#334155"),
        (ft.Icons.SCREEN_SHARE_OUTLINED, theme.PRIMARY_SOFT, theme.PRIMARY),
        (ft.Icons.PEOPLE_OUTLINE, "#F1F5F9", "#334155"),
        (ft.Icons.CHAT_OUTLINED, "#F1F5F9", "#334155"),
    ]
    buttons = [
        ft.Container(
            width=42,
            height=42,
            bgcolor=background,
            border_radius=21,
            alignment=ft.Alignment(0, 0),
            content=ft.Icon(icon, size=19, color=color),
        )
        for icon, background, color in controls
    ]
    buttons.extend(
        [
            ft.Container(width=1, height=28, bgcolor=theme.BORDER),
            build_pill(
                "Quitter l’appel",
                ft.Icons.CALL_END,
                bgcolor=theme.ERROR_SOFT,
                color=theme.ERROR,
                border_color=theme.ERROR_SOFT,
                size=12,
            ),
        ]
    )
    return ft.Row(
        alignment=ft.MainAxisAlignment.CENTER,
        controls=[
            ft.Container(
                bgcolor=theme.BG_CARD,
                border=border_all(1, theme.BORDER),
                border_radius=theme.CHIP_RADIUS,
                padding=pad_sym(h=14, v=9),
                content=ft.Row(buttons, spacing=10, tight=True),
            )
        ],
    )


def build_calls_view(page: ft.Page, backend_client=None):
    state = {"room_id": "room-demo", "messages": [], "active": True, "task": None}
    status = ft.Text("", size=12, color=theme.TEXT_MUTED)
    room_field = ft.TextField(label="ID de salle", value=state["room_id"], width=220)
    type_field = ft.TextField(label="Type", value="offer", width=160)
    payload_field = ft.TextField(
        label="Payload JSON",
        value='{"sdp":"..."}',
        multiline=True,
        min_lines=3,
        max_lines=6,
        expand=True,
    )
    messages_column = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)

    def render_messages():
        controls = []
        for msg in state["messages"]:
            sender = msg.get("sender_username") or msg.get("sender") or "?"
            created = str(msg.get("created_at", ""))[:19].replace("T", " ")
            payload = msg.get("payload", msg)
            try:
                payload_text = json.dumps(payload, ensure_ascii=False, indent=2)
            except Exception:
                payload_text = str(payload)
            controls.append(
                ft.Container(
                    bgcolor=theme.BG_CARD,
                    border_radius=10,
                    padding=pad_all(10),
                    content=ft.Column(
                        spacing=4,
                        tight=True,
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"{sender} · {msg.get('message_type', msg.get('type', 'signal'))}", size=11, weight=ft.FontWeight.BOLD, color=theme.TEXT),
                                    ft.Text(created, size=10, color=theme.TEXT_MUTED),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            ft.Text(payload_text, size=11, color=theme.TEXT, selectable=True, font_family="Consolas, monospace"),
                        ],
                    ),
                )
            )
        messages_column.controls = controls

    async def load_messages(reset=False):
        if backend_client is None or not backend_client.is_authenticated:
            status.value = "Connectez-vous au serveur dans Paramètres pour utiliser la signalisation."
            status.color = theme.WARNING
            render_messages()
            try:
                page.update()
            except Exception:
                pass
            return
        room_id = (room_field.value or "").strip() or "room-demo"
        state["room_id"] = room_id
        try:
            messages = await backend_client.list_signaling_messages(room_id)
            state["messages"] = messages
            status.value = f"Salle {room_id} — {len(messages)} message(s) de signalisation."
            status.color = theme.SUCCESS
            render_messages()
        except (BackendApiError, ValueError, TypeError, KeyError) as exc:
            status.value = f"Signalisation indisponible : {exc}"
            status.color = theme.ERROR
            logger.exception("Erreur chargement signalisation")
        try:
            page.update()
        except Exception:
            pass

    async def send_signal(_e=None):
        if backend_client is None or not backend_client.is_authenticated:
            notify(page, "Connectez-vous au serveur pour envoyer un signal.", "warning")
            return
        room_id = (room_field.value or "").strip() or "room-demo"
        message_type = (type_field.value or "signal").strip() or "signal"
        raw = (payload_field.value or "").strip() or "{}"
        try:
            payload = json.loads(raw)
            if not isinstance(payload, dict):
                payload = {"value": payload}
        except json.JSONDecodeError:
            notify(page, "Le payload doit être un JSON valide.", "error")
            return
        send_button.disabled = True
        try:
            await backend_client.send_signaling_message(room_id, message_type, payload)
            await load_messages(reset=True)
            notify(page, "Message de signalisation envoyé.", "success")
        except (BackendApiError, ValueError) as exc:
            notify(page, f"Envoi impossible : {exc}", "error")
        finally:
            send_button.disabled = False
            try:
                page.update()
            except Exception:
                pass

    async def poll_loop():
        while state["active"]:
            await asyncio.sleep(2)
            if not state["active"]:
                break
            try:
                await load_messages(reset=False)
            except Exception:
                logger.exception("Erreur polling signalisation")

    def start_polling():
        if state["task"] is not None:
            return
        try:
            if hasattr(page, "run_task"):
                state["task"] = page.run_task(poll_loop)
            else:
                loop = asyncio.get_running_loop()
                state["task"] = loop.create_task(poll_loop())
        except Exception:
            logger.exception("Impossible de démarrer le polling signalisation")

    async def on_load(_e=None):
        await load_messages(reset=True)
        start_polling()

    load_button = ft.OutlinedButton(
        "Rejoindre / Rafraîchir",
        icon=ft.Icons.REFRESH,
        on_click=lambda e: page.run_task(on_load) if hasattr(page, "run_task") else None,
    )
    send_button = ft.Button(
        "Envoyer le signal",
        icon=ft.Icons.SEND,
        on_click=lambda e: page.run_task(send_signal, e) if hasattr(page, "run_task") else None,
    )
    signaling_panel = build_card(
        ft.Column(
            spacing=12,
            controls=[
                ft.Text("Signalisation de salle (SDP/ICE)", size=16, weight=ft.FontWeight.W_700, color=theme.TEXT),
                ft.Text(
                    "La maquette média ci-dessus n'est pas reliée à WebRTC. Les messages de signalisation passent par l'API REST du backend.",
                    size=12,
                    color=theme.TEXT_MUTED,
                ),
                ft.Row(
                    controls=[room_field, load_button, status],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(
                    height=220,
                    bgcolor=theme.BG_INPUT,
                    border_radius=theme.CARD_RADIUS,
                    padding=pad_all(12),
                    content=messages_column,
                ),
                ft.Row(controls=[type_field], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                payload_field,
                ft.Row(controls=[send_button], alignment=ft.MainAxisAlignment.END),
            ],
        )
    )

    participants = ft.Column(
        width=210,
        spacing=10,
        controls=[
            _participant(
                "Sarah T.", "ST", "#D1FAE5", theme.SUCCESS, "Voix active",
                ft.Icons.MIC, theme.SUCCESS, "1,2 ms",
            ),
            _participant(
                "Alex Chen", "AC", "#E0E7FF", "#3730A3", "En sourdine",
                ft.Icons.MIC_OFF_OUTLINED, theme.TEXT_MUTED, "2,1 ms",
            ),
            _participant(
                "Vous · Nœud #12", "AD", theme.PRIMARY, "#FFFFFF", "Micro actif",
                ft.Icons.MIC, theme.SUCCESS, "192.168.1.42", you=True,
            ),
        ],
    )

    view = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=16,
        controls=[
            build_card(
                ft.Column(
                    spacing=12,
                    controls=[
                        ft.Row(
                            spacing=10,
                            controls=[
                                build_status_dot(size=12),
                                ft.Text(
                                    "Salle : Laboratoire de génie logiciel",
                                    size=16,
                                    weight=ft.FontWeight.W_700,
                                    color=theme.TEXT,
                                    expand=True,
                                ),
                                build_pill(
                                    "Aperçu UI",
                                    bgcolor=theme.PRIMARY_SOFT,
                                    color=theme.PRIMARY,
                                    border_color=theme.PRIMARY_SOFT,
                                ),
                            ],
                        ),
                        ft.Text(
                            "Maquette d’appel P2P local — les commandes média ne sont pas encore reliées à WebRTC.",
                            size=12,
                            color=theme.TEXT_MUTED,
                        ),
                        ft.Row(
                            wrap=True,
                            spacing=8,
                            controls=[
                                build_pill("3 participants", ft.Icons.PEOPLE_OUTLINE),
                                build_pill("Mesh local", ft.Icons.WIFI, bgcolor=theme.SUCCESS_SOFT, color=theme.SUCCESS, border_color="#BBF0D6"),
                                build_pill("Latence indicative : 1,8 ms", ft.Icons.SPEED),
                            ],
                        ),
                    ],
                ),
                padding=18,
            ),
            ft.Row(
                spacing=14,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[_screen_share_preview(), participants],
            ),
            _call_controls(),
            signaling_panel,
            ft.Container(height=8),
        ],
    )

    try:
        if hasattr(page, "run_task"):
            page.run_task(on_load)
        else:
            asyncio.get_running_loop().create_task(on_load())
    except Exception:
        logger.exception("Chargement initial signalisation impossible")

    def dispose():
        state["active"] = False
        task = state.get("task")
        if task is not None:
            try:
                task.cancel()
            except Exception:
                pass

    return view, dispose
