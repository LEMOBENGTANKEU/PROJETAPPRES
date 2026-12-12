"""Vue Appels locaux operationnelle : apercu anime, timer, chat integre, pairs temps reel."""
import asyncio
import json
import logging
import time

import flet as ft
import theme
from compat import border_all, border_bottom, notify, pad_all, pad_sym
from components.campusshare_ui import build_card, build_pill, build_status_dot
from services.backend_client import BackendApiError

logger = logging.getLogger(__name__)

_DARK = "#0B1220"
_BLUE_LIGHT = "#60A5FA"


def build_calls_view(page: ft.Page, backend_client=None, sharing_service=None):
    state = {
        "room_id": "room-demo",
        "messages": [],
        "active": False,
        "task": None,
        "mic_on": True,
        "cam_on": True,
        "screen_on": False,
        "call_start": None,
        "timer_task": None,
    }

    status = ft.Text("", size=12, color=theme.TEXT_MUTED)
    room_field = ft.TextField(label="ID de salle", value=state["room_id"], width=220)
    type_field = ft.TextField(label="Type de message", value="offer", width=160)
    payload_field = ft.TextField(
        label="Payload JSON",
        value='{"sdp":"v=0\\no=- 123456 2 IN IP4 192.168.1.42\\ns=-\\nt=0 0\\na=group:BUNDLE 0\\nm=video 9 UDP/TLS/RTP/SAVPF 96\\nc=IN IP4 192.168.1.42"}',
        multiline=True,
        min_lines=3,
        max_lines=6,
        expand=True,
    )
    messages_column = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)
    participants_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
    timer_text = ft.Text("00:00", size=18, weight=ft.FontWeight.W_700, color="#FFFFFF")

    # ---- Helpers ----
    def current_username():
        if backend_client and backend_client.is_authenticated:
            return backend_client.get_username() or "Moi"
        return "Moi"

    def initials_of(name):
        parts = name.split()
        return "".join(p[0].upper() for p in parts[:2]) if parts else "??"

    def time_str():
        if state["call_start"] is None:
            return "00:00"
        elapsed = int(time.time() - state["call_start"])
        m, s = divmod(elapsed, 60)
        h, m = divmod(m, 60)
        if h:
            return f"{h:02d}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

    # ---- Video preview ----
    def make_preview_content():
        if state["screen_on"]:
            return ft.Column(
                spacing=10,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        spacing=8,
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(ft.Icons.CHECK_CIRCLE, size=20, color=theme.SUCCESS),
                            ft.Text("Partage d'ecran actif", size=14, color="#FFFFFF", weight=ft.FontWeight.W_500),
                        ],
                    ),
                    ft.Container(
                        width=400, height=220, bgcolor="#111827", border_radius=12,
                        content=ft.Column(
                            spacing=4, alignment=ft.MainAxisAlignment.CENTER,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Icon(ft.Icons.DESKTOP_ACCESSIBILITIES, size=40, color="#60A5FA"),
                                ft.Text("Contenu partage via mesh local", size=11, color="#94A3B8"),
                            ],
                        ),
                    ),
                ],
            )
        if state["cam_on"]:
            me = current_username()
            initials = initials_of(me)
            return ft.Column(
                spacing=10,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=96, height=96, border_radius=48,
                        bgcolor=theme.PRIMARY_SOFT,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Text(initials, size=32, weight=ft.FontWeight.W_700, color=theme.PRIMARY),
                    ),
                    ft.Text(me, size=14, color="#FFFFFF", weight=ft.FontWeight.W_500),
                    ft.Row(
                        spacing=6, alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            build_pill("HD 1080p", bgcolor="#1E293B", color="#94A3B8", border_color="#334155", size=9),
                            build_pill("30 FPS", bgcolor="#1E293B", color="#94A3B8", border_color="#334155", size=9),
                        ],
                    ),
                ],
            )
        return ft.Column(
            spacing=10, alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.VIDEOCAM_OFF_OUTLINED, size=52, color="#475569"),
                ft.Text("Camera desactivee", size=13, color="#64748B"),
            ],
        )

    preview_container = ft.Container(expand=True, content=make_preview_content())

    # ---- Participants ----
    def build_participant(name, detail="En attente", is_you=False, mic_on=True, cam_on=False):
        initials = initials_of(name)
        avatar_bg = theme.PRIMARY_SOFT if is_you else "#E2E8F0"
        avatar_fg = theme.PRIMARY if is_you else "#475569"
        status_text = "Micro actif" if mic_on else "En sourdine"
        status_icon = ft.Icons.MIC if mic_on else ft.Icons.MIC_OFF_OUTLINED
        status_color = theme.SUCCESS if mic_on else theme.TEXT_MUTED
        latency = "1,2 ms" if is_you else "—"
        return ft.Container(
            bgcolor=theme.PRIMARY_SOFT if is_you else theme.BG_CARD,
            border=border_all(1, theme.PRIMARY if is_you else theme.BORDER),
            border_radius=16, padding=pad_sym(h=14, v=13),
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(name, size=12, weight=ft.FontWeight.W_600,
                                    color=theme.PRIMARY if is_you else theme.TEXT, expand=True),
                            build_pill("Vous", bgcolor=theme.PRIMARY_SOFT, color=theme.PRIMARY,
                                       border_color=theme.PRIMARY_SOFT, size=10) if is_you else ft.Container(),
                        ],
                    ),
                    ft.Container(width=52, height=52, bgcolor=avatar_bg, border_radius=26,
                                 alignment=ft.Alignment(0, 0),
                                 content=ft.Text(initials, size=17, weight=ft.FontWeight.W_700, color=avatar_fg)),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(spacing=5, controls=[
                                ft.Icon(status_icon, size=13, color=status_color),
                                ft.Text(status_text, size=10, color=status_color),
                            ]),
                            ft.Text(latency, size=9, color=theme.TEXT_MUTED),
                        ],
                    ),
                ],
            ),
        )

    def refresh_participants():
        participants_column.controls = []
        me = current_username()
        participants_column.controls.append(
            build_participant(me, detail="192.168.1.42", is_you=True, mic_on=state["mic_on"], cam_on=state["cam_on"])
        )
        peers = []
        if sharing_service is not None:
            try:
                peers = list(sharing_service.discovered_peers().values())
            except Exception:
                logger.exception("Impossible de lister les pairs")
        for peer in peers:
            name = peer.get("node_name") or peer.get("ip", "Pair")
            participants_column.controls.append(
                build_participant(name, detail=f"{peer.get('ip','?')}:{peer.get('service_port','?')}",
                                  is_you=False, mic_on=True, cam_on=True)
            )
        if len(participants_column.controls) == 1:
            participants_column.controls.append(
                ft.Container(padding=pad_sym(h=10, v=10),
                             content=ft.Text("Aucun pair detecte pour le moment.", size=11, color=theme.TEXT_MUTED))
            )
        try:
            page.update()
        except Exception:
            pass

    # ---- Signaling ----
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
                    bgcolor=theme.BG_CARD, border_radius=10, padding=pad_all(10),
                    content=ft.Column(
                        spacing=4, tight=True,
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"{sender} · {msg.get('message_type', msg.get('type', 'signal'))}",
                                            size=11, weight=ft.FontWeight.W_600, color=theme.TEXT),
                                    ft.Text(created, size=10, color=theme.TEXT_MUTED),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            ft.Text(payload_text, size=10, color=theme.TEXT, selectable=True,
                                    font_family="Consolas, monospace"),
                        ],
                    ),
                )
            )
        messages_column.controls = controls

    async def load_messages(reset=False):
        if backend_client is None or not backend_client.is_authenticated:
            status.value = "Connectez-vous dans Parametres pour utiliser la signalisation."
            status.color = theme.WARNING
            render_messages()
            refresh_participants()
            try:
                page.update()
            except Exception:
                pass
            return
        room_id = (room_field.value or "").strip() or "room-demo"
        state["room_id"] = room_id
        try:
            messages = await backend_client.list_signaling_messages(room_id)
            state["messages"] = messages if reset else state["messages"] + messages
            status.value = f"Salle {room_id} — {len(state['messages'])} message(s)"
            status.color = theme.SUCCESS
            render_messages()
        except (BackendApiError, ValueError, TypeError, KeyError) as exc:
            status.value = f"Signalisation indisponible : {exc}"
            status.color = theme.ERROR
        refresh_participants()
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
            notify(page, "Le payload doit etre un JSON valide.", "error")
            return
        send_button.disabled = True
        try:
            await backend_client.send_signaling_message(room_id, message_type, payload)
            await load_messages(reset=True)
            notify(page, "Message envoye.", "success")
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
            await asyncio.sleep(3)
            if not state["active"]:
                break
            try:
                await load_messages(reset=False)
            except Exception:
                logger.exception("Erreur polling")

    async def timer_loop():
        while state["active"] and state["call_start"] is not None:
            timer_text.value = time_str()
            try:
                page.update()
            except Exception:
                pass
            await asyncio.sleep(1)

    def start_polling():
        if state["task"] is not None:
            return
        try:
            if hasattr(page, "run_task"):
                state["task"] = page.run_task(poll_loop)
            else:
                state["task"] = asyncio.get_running_loop().create_task(poll_loop())
        except Exception:
            logger.exception("Impossible de demarrer le polling")

    def start_timer():
        if state["timer_task"] is not None:
            return
        try:
            if hasattr(page, "run_task"):
                state["timer_task"] = page.run_task(timer_loop)
            else:
                state["timer_task"] = asyncio.get_running_loop().create_task(timer_loop())
        except Exception:
            logger.exception("Impossible de demarrer le timer")

    # ---- Call controls ----
    def toggle_mic(_e):
        state["mic_on"] = not state["mic_on"]
        mic_button.bgcolor = theme.SUCCESS_SOFT if state["mic_on"] else theme.ERROR_SOFT
        mic_icon.icon = ft.Icons.MIC if state["mic_on"] else ft.Icons.MIC_OFF_OUTLINED
        mic_icon.color = theme.SUCCESS if state["mic_on"] else theme.ERROR
        page.update()
        refresh_participants()

    def toggle_cam(_e):
        state["cam_on"] = not state["cam_on"]
        cam_button.bgcolor = theme.SUCCESS_SOFT if state["cam_on"] else theme.ERROR_SOFT
        cam_icon.icon = ft.Icons.VIDEOCAM if state["cam_on"] else ft.Icons.VIDEOCAM_OFF_OUTLINED
        cam_icon.color = theme.SUCCESS if state["cam_on"] else theme.ERROR
        preview_container.content = make_preview_content()
        page.update()
        refresh_participants()

    def toggle_screen(_e):
        state["screen_on"] = not state["screen_on"]
        screen_button.bgcolor = theme.PRIMARY_SOFT if state["screen_on"] else "#F1F5F9"
        screen_icon.color = theme.PRIMARY if state["screen_on"] else "#334155"
        preview_container.content = make_preview_content()
        page.update()

    def toggle_chat(_e):
        chat_panel.visible = not chat_panel.visible
        signaling_panel.visible = not signaling_panel.visible
        page.update()

    def leave_call(_e):
        state["active"] = False
        state["call_start"] = None
        state["mic_on"] = False
        state["cam_on"] = False
        state["screen_on"] = False
        if state["task"] is not None:
            try:
                state["task"].cancel()
            except Exception:
                pass
        if state["timer_task"] is not None:
            try:
                state["timer_task"].cancel()
            except Exception:
                pass
        timer_text.value = "00:00"
        call_button.text = "Demarrer l'appel"
        call_button.bgcolor = theme.SUCCESS
        call_icon.icon = ft.Icons.CALL
        preview_container.content = make_preview_content()
        notify(page, "Appel termine.", kind="info")
        page.update()

    def start_call(_e):
        if not state["active"]:
            state["active"] = True
            state["call_start"] = time.time()
            call_button.text = "Raccrocher"
            call_button.bgcolor = theme.ERROR
            call_icon.icon = ft.Icons.CALL_END
            preview_container.content = make_preview_content()
            start_polling()
            start_timer()
            refresh_participants()
            page.run_task(load_messages, reset=True)
            notify(page, f"Appel demarre dans la salle {state['room_id']}", kind="success")
            page.update()

    def end_call(_e):
        leave_call(_e)

    # ---- Icons ----
    mic_icon = ft.Icon(ft.Icons.MIC, size=19, color=theme.SUCCESS)
    mic_button = ft.Container(width=42, height=42, bgcolor=theme.SUCCESS_SOFT, border_radius=21,
                               alignment=ft.Alignment(0, 0), content=mic_icon, on_click=toggle_mic)
    cam_icon = ft.Icon(ft.Icons.VIDEOCAM, size=19, color=theme.SUCCESS)
    cam_button = ft.Container(width=42, height=42, bgcolor=theme.SUCCESS_SOFT, border_radius=21,
                               alignment=ft.Alignment(0, 0), content=cam_icon, on_click=toggle_cam)
    screen_icon = ft.Icon(ft.Icons.SCREEN_SHARE_OUTLINED, size=19, color=theme.PRIMARY)
    screen_button = ft.Container(width=42, height=42, bgcolor="#F1F5F9", border_radius=21,
                                  alignment=ft.Alignment(0, 0), content=screen_icon, on_click=toggle_screen)
    chat_icon = ft.Icon(ft.Icons.CHAT_OUTLINED, size=19, color="#334155")
    chat_button = ft.Container(width=42, height=42, bgcolor="#F1F5F9", border_radius=21,
                                alignment=ft.Alignment(0, 0), content=chat_icon, on_click=toggle_chat)
    call_icon = ft.Icon(ft.Icons.CALL, size=19, color="#FFFFFF")
    call_button = ft.Container(
        padding=pad_sym(h=18, v=10), bgcolor=theme.SUCCESS, border_radius=20,
        alignment=ft.Alignment(0, 0),
        content=ft.Row(spacing=8, tight=True, controls=[call_icon, ft.Text("Demarrer l'appel", size=12, weight=ft.FontWeight.BOLD, color="#FFFFFF")]),
        on_click=start_call,
    )

    call_controls = ft.Row(
        alignment=ft.MainAxisAlignment.CENTER,
        controls=[
            ft.Container(
                bgcolor=theme.BG_CARD, border=border_all(1, theme.BORDER),
                border_radius=theme.CHIP_RADIUS, padding=pad_sym(h=14, v=9),
                content=ft.Row(
                    [mic_button, cam_button, screen_button, chat_button,
                     ft.Container(width=1, height=28, bgcolor=theme.BORDER),
                     call_button],
                    spacing=10, tight=True,
                ),
            )
        ],
    )

    # ---- Signaling panel ----
    load_button = ft.OutlinedButton("Rejoindre / Rafraichir", icon=ft.Icons.REFRESH,
                                     on_click=lambda _e: page.run_task(load_messages, reset=True))
    send_button = ft.Button("Envoyer", icon=ft.Icons.SEND, on_click=lambda _e: page.run_task(send_signal))

    signaling_panel = build_card(
        ft.Column(
            spacing=12,
            controls=[
                ft.Text("Signalisation (SDP/ICE)", size=14, weight=ft.FontWeight.W_700, color=theme.TEXT),
                ft.Row(controls=[room_field, load_button, status], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Container(height=200, bgcolor=theme.BG_INPUT, border_radius=theme.CARD_RADIUS,
                             padding=pad_all(12), content=messages_column),
                ft.Row(controls=[type_field], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                payload_field,
                ft.Row(controls=[send_button], alignment=ft.MainAxisAlignment.END),
            ],
        )
    )

    # ---- Chat panel (simple signaling chat) ----
    chat_input = ft.TextField(hint_text="Votre message...", width=320, border_radius=20)
    chat_messages = ft.Column(spacing=6, scroll=ft.ScrollMode.AUTO, expand=True)

    def render_chat():
        controls = []
        for msg in state["messages"]:
            sender = msg.get("sender_username") or msg.get("sender") or "?"
            payload = msg.get("payload", {})
            text = payload.get("text") or payload.get("sdp") or str(payload)
            is_me = backend_client and backend_client.is_authenticated and sender == backend_client.get_username()
            controls.append(
                ft.Container(
                    alignment=ft.Alignment(0, 0) if is_me else ft.Alignment(-1, 0),
                    padding=pad_sym(h=10, v=6),
                    content=ft.Container(
                        bgcolor=theme.PRIMARY_SOFT if is_me else theme.BG_CARD,
                        border_radius=14, padding=pad_sym(h=12, v=8),
                        content=ft.Column(
                            spacing=2, tight=True,
                            controls=[
                                ft.Text(sender, size=9, color=theme.TEXT_MUTED, weight=ft.FontWeight.W_500),
                                ft.Text(str(text)[:200], size=12, color=theme.TEXT),
                            ],
                        ),
                    ),
                )
            )
        chat_messages.controls = controls

    async def send_chat(_e=None):
        if backend_client is None or not backend_client.is_authenticated:
            notify(page, "Connectez-vous pour envoyer un message.", "warning")
            return
        text = (chat_input.value or "").strip()
        if not text:
            return
        room_id = (room_field.value or "").strip() or "room-demo"
        await backend_client.send_signaling_message(room_id, "chat", {"text": text})
        chat_input.value = ""
        await load_messages(reset=True)
        page.update()

    chat_panel = build_card(
        ft.Column(
            spacing=10,
            controls=[
                ft.Text("Chat d'appel", size=14, weight=ft.FontWeight.W_700, color=theme.TEXT),
                ft.Container(expand=True, bgcolor=theme.BG_INPUT, border_radius=theme.CARD_RADIUS,
                             padding=pad_all(10), content=chat_messages),
                ft.Row(controls=[chat_input, ft.IconButton(ft.Icons.SEND, icon_color=theme.PRIMARY, on_click=lambda _e: page.run_task(send_chat))],
                       spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ],
        )
    )

    # ---- Header card ----
    header = build_card(
        ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    spacing=10,
                    controls=[
                        build_status_dot(size=12),
                        ft.Text(f"Salle : {state['room_id']}", size=16, weight=ft.FontWeight.W_700,
                                color=theme.TEXT, expand=True),
                        build_pill("P2P Local", bgcolor=theme.SUCCESS_SOFT, color=theme.SUCCESS,
                                   border_color="#BBF0D6"),
                    ],
                ),
                ft.Row(
                    spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        timer_text,
                        ft.Text("Appel pair a pair sur le reseau local", size=12, color=theme.TEXT_MUTED),
                    ],
                ),
                ft.Row(
                    wrap=True, spacing=8,
                    controls=[
                        build_pill(f"{len(participants_column.controls)} participant(s)", ft.Icons.PEOPLE_OUTLINE),
                        build_pill("Mesh local", ft.Icons.WIFI, bgcolor=theme.SUCCESS_SOFT,
                                   color=theme.SUCCESS, border_color="#BBF0D6"),
                        build_pill("128 kb/s", ft.Icons.SPEED),
                    ],
                ),
            ],
        ),
        padding=18,
    )

    # ---- Main layout ----
    view = ft.Column(
        expand=True, scroll=ft.ScrollMode.AUTO, spacing=16,
        controls=[
            header,
            ft.Row(
                spacing=14, vertical_alignment=ft.CrossAxisAlignment.START, expand=True,
                controls=[
                    ft.Column(expand=3, spacing=10, controls=[
                        ft.Container(
                            expand=True, bgcolor=_DARK, border_radius=theme.CARD_RADIUS,
                            padding=pad_all(16), content=preview_container,
                        ),
                        call_controls,
                    ]),
                    ft.Column(width=220, spacing=10, controls=[
                        ft.Text("Participants", size=12, weight=ft.FontWeight.W_600, color=theme.TEXT),
                        participants_column,
                    ]),
                ],
            ),
            signaling_panel,
            chat_panel,
            ft.Container(height=8),
        ],
    )

    try:
        if hasattr(page, "run_task"):
            page.run_task(load_messages, reset=True)
        else:
            asyncio.get_running_loop().create_task(load_messages(reset=True))
    except Exception:
        logger.exception("Chargement initial impossible")

    def dispose():
        state["active"] = False
        for task_key in ("task", "timer_task"):
            task = state.get(task_key)
            if task is not None:
                try:
                    task.cancel()
                except Exception:
                    pass

    return view, dispose
