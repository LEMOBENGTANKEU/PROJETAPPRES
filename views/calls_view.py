"""Vue Appels locaux dynamique : pairs reels, controles fonctionnels, signalisation live."""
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


def build_calls_view(page: ft.Page, backend_client=None, sharing_service=None):
    state = {
        "room_id": "room-demo",
        "messages": [],
        "active": True,
        "task": None,
        "mic_on": True,
        "cam_on": True,
        "screen_on": False,
        "participants": [],
    }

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
    participants_column = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
    preview_placeholder = ft.Column(
        spacing=10,
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Icon(ft.Icons.VIDEOCAM_OFF_OUTLINED, size=48, color="#475569"),
            ft.Text("Aucun flux actif", size=13, color="#64748B"),
        ],
    )

    # ---- Participants ----
    def current_username():
        if backend_client and backend_client.is_authenticated:
            return backend_client.get_username() or "Moi"
        return "Moi"

    def initials_of(name):
        parts = name.split()
        return "".join(p[0].upper() for p in parts[:2]) if parts else "??"

    def build_participant(name, detail="En attente", is_you=False, mic_on=True):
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
                                color=theme.PRIMARY if is_you else theme.TEXT,
                                expand=True,
                            ),
                            build_pill(
                                "Vous",
                                bgcolor=theme.PRIMARY_SOFT,
                                color=theme.PRIMARY,
                                border_color=theme.PRIMARY_SOFT,
                                size=10,
                            )
                            if is_you
                            else ft.Container(),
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
                                    ft.Text(status_text, size=10, color=status_color),
                                ],
                            ),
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
            build_participant(me, detail="192.168.1.42", is_you=True, mic_on=state["mic_on"])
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
                build_participant(name, detail=f"{peer.get('ip','?')}:{peer.get('service_port','?')}", is_you=False, mic_on=True)
            )
        if len(participants_column.controls) == 1:
            participants_column.controls.append(
                ft.Container(
                    padding=pad_sym(h=10, v=10),
                    content=ft.Text("Aucun pair detecte pour le moment.", size=11, color=theme.TEXT_MUTED),
                )
            )
        try:
            page.update()
        except Exception:
            pass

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
                                    ft.Text(f"{sender} · {msg.get('message_type', msg.get('type', 'signal'))}", size=11, weight=ft.FontWeight.W_600, color=theme.TEXT),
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
            status.value = "Connectez-vous au serveur dans Parametres pour utiliser la signalisation."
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
            if reset:
                state["messages"] = messages
            else:
                state["messages"].extend(messages)
            status.value = f"Salle {room_id} — {len(state['messages'])} message(s) de signalisation."
            status.color = theme.SUCCESS
            render_messages()
        except (BackendApiError, ValueError, TypeError, KeyError) as exc:
            status.value = f"Signalisation indisponible : {exc}"
            status.color = theme.ERROR
            logger.exception("Erreur chargement signalisation")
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
            notify(page, "Message de signalisation envoye.", "success")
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
            logger.exception("Impossible de demarrer le polling signalisation")

    async def on_load(_e=None):
        await load_messages(reset=True)
        start_polling()
        refresh_participants()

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
        page.update()

    def toggle_screen(_e):
        state["screen_on"] = not state["screen_on"]
        screen_button.bgcolor = theme.PRIMARY_SOFT if state["screen_on"] else "#F1F5F9"
        screen_icon.color = theme.PRIMARY if state["screen_on"] else "#334155"
        if state["screen_on"]:
            preview_placeholder.controls = [
                ft.Row(
                    spacing=8,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(ft.Icons.CHECK_CIRCLE, size=18, color=theme.SUCCESS),
                        ft.Text("Partage d'ecran actif", size=13, color=theme.SUCCESS),
                    ],
                )
            ]
        else:
            preview_placeholder.controls = [
                ft.Icon(ft.Icons.VIDEOCAM_OFF_OUTLINED, size=48, color="#475569"),
                ft.Text("Aucun flux actif", size=13, color="#64748B"),
            ]
        page.update()

    def leave_call(_e):
        state["active"] = False
        state["mic_on"] = False
        state["cam_on"] = False
        state["screen_on"] = False
        if state["task"] is not None:
            try:
                state["task"].cancel()
            except Exception:
                pass
        notify(page, "Appel termine.", kind="info")
        page.update()

    mic_icon = ft.Icon(ft.Icons.MIC, size=19, color=theme.SUCCESS)
    mic_button = ft.Container(
        width=42, height=42, bgcolor=theme.SUCCESS_SOFT, border_radius=21,
        alignment=ft.Alignment(0, 0), content=mic_icon, on_click=toggle_mic,
    )
    cam_icon = ft.Icon(ft.Icons.VIDEOCAM, size=19, color=theme.SUCCESS)
    cam_button = ft.Container(
        width=42, height=42, bgcolor=theme.SUCCESS_SOFT, border_radius=21,
        alignment=ft.Alignment(0, 0), content=cam_icon, on_click=toggle_cam,
    )
    screen_icon = ft.Icon(ft.Icons.SCREEN_SHARE_OUTLINED, size=19, color=theme.PRIMARY)
    screen_button = ft.Container(
        width=42, height=42, bgcolor="#F1F5F9", border_radius=21,
        alignment=ft.Alignment(0, 0), content=screen_icon, on_click=toggle_screen,
    )
    people_button = ft.Container(
        width=42, height=42, bgcolor="#F1F5F9", border_radius=21,
        alignment=ft.Alignment(0, 0), content=ft.Icon(ft.Icons.PEOPLE_OUTLINE, size=19, color="#334155"),
    )
    chat_button = ft.Container(
        width=42, height=42, bgcolor="#F1F5F9", border_radius=21,
        alignment=ft.Alignment(0, 0), content=ft.Icon(ft.Icons.CHAT_OUTLINED, size=19, color="#334155"),
    )

    call_controls = ft.Row(
        alignment=ft.MainAxisAlignment.CENTER,
        controls=[
            ft.Container(
                bgcolor=theme.BG_CARD, border=border_all(1, theme.BORDER),
                border_radius=theme.CHIP_RADIUS, padding=pad_sym(h=14, v=9),
                content=ft.Row(
                    [mic_button, cam_button, screen_button, people_button, chat_button,
                     ft.Container(width=1, height=28, bgcolor=theme.BORDER),
                     build_pill("Quitter l'appel", ft.Icons.CALL_END,
                                 bgcolor=theme.ERROR_SOFT, color=theme.ERROR,
                                 border_color=theme.ERROR_SOFT, size=12, on_click=leave_call)],
                    spacing=10, tight=True,
                ),
            )
        ],
    )

    # ---- Buttons ----
    load_button = ft.OutlinedButton(
        "Rejoindre / Rafraichir",
        icon=ft.Icons.REFRESH,
        on_click=lambda _e: page.run_task(on_load),
    )
    send_button = ft.Button(
        "Envoyer le signal",
        icon=ft.Icons.SEND,
        on_click=lambda _e: page.run_task(send_signal),
    )

    # ---- Signaling panel ----
    signaling_panel = build_card(
        ft.Column(
            spacing=12,
            controls=[
                ft.Text("Signalisation de salle (SDP/ICE)", size=16, weight=ft.FontWeight.W_700, color=theme.TEXT),
                ft.Text(
                    "Les messages de signalisation passent par l'API REST du backend. "
                    "Uploadez/downloadez les SDP et ICE candidates ici.",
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

    # ---- Main view ----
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
                                    f"Salle : {state['room_id']}",
                                    size=16,
                                    weight=ft.FontWeight.W_700,
                                    color=theme.TEXT,
                                    expand=True,
                                ),
                                build_pill(
                                    "P2P Local",
                                    bgcolor=theme.SUCCESS_SOFT,
                                    color=theme.SUCCESS,
                                    border_color="#BBF0D6",
                                ),
                            ],
                        ),
                        ft.Text(
                            "Appel pair a pair sur le reseau local du campus.",
                            size=12,
                            color=theme.TEXT_MUTED,
                        ),
                        ft.Row(
                            wrap=True,
                            spacing=8,
                            controls=[
                                build_pill(f"{len(participants_column.controls)} participant(s)", ft.Icons.PEOPLE_OUTLINE),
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
                expand=True,
                controls=[
                    ft.Column(
                        expand=3,
                        spacing=10,
                        controls=[
                            ft.Container(
                                expand=True,
                                bgcolor=_DARK,
                                border_radius=theme.CARD_RADIUS,
                                padding=pad_all(20),
                                content=preview_placeholder,
                            ),
                        ],
                    ),
                    ft.Column(
                        width=220,
                        spacing=10,
                        controls=[
                            ft.Text("Participants", size=12, weight=ft.FontWeight.W_600, color=theme.TEXT),
                            participants_column,
                        ],
                    ),
                ],
            ),
            call_controls,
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
        try:
            refresh_participants()
        except Exception:
            pass

    return view, dispose
