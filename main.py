import flet as ft
import requests
import threading
import time
import json
import urllib.parse

# ================= CONFIGURATION =================
SUPABASE_URL = "https://rbrffwvwkyhfijplfkez.supabase.co"
SUPABASE_KEY = "sb_publishable_4EBghX9Dzj7XssRibimVQg_CvEguXik"
# =================================================

ASH_BG = "#2B2D31"
ASH_SIDEBAR = "#1E1F22"
ASH_BUBBLE = "#383A40"
BLUE_PRIMARY = "#2563EB"
TEXT_COLOR = "#F3F4F6"
TEXT_MUTED = "#9CA3AF"
DANGER = "#EF4444"

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}


def sb_select(table, params=""):
    r = requests.get(f"{SUPABASE_URL}/rest/v1/{table}?{params}", headers=HEADERS, timeout=10)
    r.raise_for_status()
    return r.json()


def sb_insert(table, payload):
    r = requests.post(f"{SUPABASE_URL}/rest/v1/{table}", headers=HEADERS, json=payload, timeout=10)
    r.raise_for_status()
    return r.json()


def sb_update(table, params, payload):
    r = requests.patch(f"{SUPABASE_URL}/rest/v1/{table}?{params}", headers=HEADERS, json=payload, timeout=10)
    r.raise_for_status()
    return r.json()


def sb_upload(path, file_bytes, content_type="application/octet-stream"):
    up_headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": content_type,
        "x-upsert": "true",
    }
    r = requests.post(
        f"{SUPABASE_URL}/storage/v1/object/chat-media/{path}",
        headers=up_headers,
        data=file_bytes,
        timeout=20,
    )
    r.raise_for_status()
    return f"{SUPABASE_URL}/storage/v1/object/public/chat-media/{path}"


def main(page: ft.Page):
    page.title = "Chat JHC"
    page.bgcolor = ASH_BG
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0

    state = {
        "user": None,
        "peer": None,
        "temp_email": "",
        "temp_name": "",
        "otp_expiry": 0,
        "timer_active": False,
        "sync_active": False,
        "last_msg_hash": "",
        "last_users_hash": "",
        "upload_mode": "chat",
    }

    def render_avatar(url, name, size=42):
        if url:
            return ft.Container(
                width=size,
                height=size,
                border_radius=size // 2,
                clip_behavior=ft.ClipBehavior.HARD_EDGE,
                content=ft.Image(src=url, width=size, height=size, fit=ft.ImageFit.COVER),
            )
        initial = (name or "?")[0].upper()
        return ft.Container(
            width=size,
            height=size,
            border_radius=size // 2,
            bgcolor=BLUE_PRIMARY,
            alignment=ft.alignment.center,
            content=ft.Text(initial, color="white", weight=ft.FontWeight.BOLD, size=size * 0.42),
        )

    def on_file_picked(e: ft.FilePickerResultEvent):
        if not e.files or not e.files[0].path:
            return
        file_obj = e.files[0]

        def upload_worker():
            try:
                with open(file_obj.path, "rb") as f:
                    file_bytes = f.read()

                clean_name = file_obj.name.replace(" ", "_")
                if state["upload_mode"] == "avatar":
                    safe_mail = state["user"]["email"].replace("@", "_").replace(".", "_")
                    storage_path = f"avatar_{safe_mail}_{int(time.time())}.png"
                    pub_url = sb_upload(storage_path, file_bytes, "image/png")
                    sb_update("users", f"email=eq.{urllib.parse.quote(state['user']['email'])}", {"avatar_url": pub_url})
                    state["user"]["avatar_url"] = pub_url
                    show_settings_screen("Profile picture updated!")
                else:
                    if not state["peer"]:
                        return
                    ext = clean_name.split(".")[-1].lower()
                    is_img = ext in ["png", "jpg", "jpeg", "gif", "webp"]
                    storage_path = f"{int(time.time())}_{clean_name}"
                    pub_url = sb_upload(storage_path, file_bytes)
                    sb_insert("messages", {
                        "sender_email": state["user"]["email"],
                        "receiver_email": state["peer"]["email"],
                        "content": file_obj.name,
                        "msg_type": "image" if is_img else "file",
                        "file_url": pub_url,
                        "file_name": file_obj.name,
                    })
                    state["last_msg_hash"] = ""
                    refresh_messages()
            except Exception as ex:
                page.snack_bar = ft.SnackBar(ft.Text(f"Upload failed: {ex}"))
                page.snack_bar.open = True
                page.update()

        threading.Thread(target=upload_worker, daemon=True).start()

    file_picker = ft.FilePicker(on_result=on_file_picked)
    page.overlay.append(file_picker)

    # ---------------- 1. AUTH SCREEN ----------------
    def show_auth_screen():
        state["timer_active"] = False
        state["sync_active"] = False
        page.controls.clear()

        name_field = ft.TextField(label="Your Display Name (For New Users)", bgcolor=ASH_BG, border_color="#3F4147")
        email_field = ft.TextField(label="Enter Email Address", keyboard_type=ft.KeyboardType.EMAIL, bgcolor=ASH_BG, border_color="#3F4147")
        status_text = ft.Text("", color=DANGER, size=13)

        def handle_send_otp(e):
            email = (email_field.value or "").strip().lower()
            name = (name_field.value or "").strip()
            if "@" not in email:
                status_text.value = "Please enter a valid email address."
                page.update()
                return

            send_btn.disabled = True
            send_btn.text = "Sending OTP..."
            status_text.value = ""
            page.update()

            def otp_thread():
                try:
                    existing = sb_select("users", f"email=eq.{urllib.parse.quote(email)}")
                    if not existing and not name:
                        status_text.value = "New user! Please enter your Display Name above."
                        send_btn.disabled = False
                        send_btn.text = "Send OTP"
                        page.update()
                        return

                    r = requests.post(
                        f"{SUPABASE_URL}/auth/v1/otp",
                        headers={"apikey": SUPABASE_KEY, "Content-Type": "application/json"},
                        json={"email": email},
                        timeout=10,
                    )
                    r.raise_for_status()
                    state["temp_email"] = email
                    state["temp_name"] = name if name else existing[0]["username"]
                    show_otp_screen()
                except Exception as ex:
                    status_text.value = f"Error: {ex}"
                    send_btn.disabled = False
                    send_btn.text = "Send OTP"
                    page.update()

            threading.Thread(target=otp_thread, daemon=True).start()

        send_btn = ft.ElevatedButton("Send OTP", bgcolor=BLUE_PRIMARY, color="white", width=320, height=46, on_click=handle_send_otp)
        card = ft.Container(
            bgcolor=ASH_SIDEBAR,
            padding=24,
            margin=20,
            border_radius=16,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=14,
                controls=[
                    ft.Text("Chat JHC", size=30, weight=ft.FontWeight.BOLD, color=BLUE_PRIMARY),
                    ft.Text("Register or Login with Email OTP", color=TEXT_MUTED, size=14),
                    name_field,
                    email_field,
                    status_text,
                    send_btn,
                ],
            ),
        )
        page.add(ft.Container(expand=True, alignment=ft.alignment.center, content=card))
        page.update()

    # ---------------- 2. OTP SCREEN ----------------
    def show_otp_screen():
        page.controls.clear()
        state["otp_expiry"] = time.time() + 300
        state["timer_active"] = True

        timer_text = ft.Text("Time remaining: 05:00", color="#38BDF8", weight=ft.FontWeight.BOLD, size=15)
        otp_field = ft.TextField(label="Enter 6-Digit OTP", text_align=ft.TextAlign.CENTER, max_length=6, keyboard_type=ft.KeyboardType.NUMBER, bgcolor=ASH_BG)
        status_text = ft.Text("", color=DANGER, size=13)

        def handle_verify(e):
            code = (otp_field.value or "").strip()
            if len(code) < 6:
                status_text.value = "Enter the 6-digit code from your email."
                page.update()
                return

            verify_btn.disabled = True
            verify_btn.text = "Verifying..."
            page.update()

            def verify_thread():
                try:
                    r = requests.post(
                        f"{SUPABASE_URL}/auth/v1/verify",
                        headers={"apikey": SUPABASE_KEY, "Content-Type": "application/json"},
                        json={"email": state["temp_email"], "token": code, "type": "email"},
                        timeout=10,
                    )
                    r.raise_for_status()
                    state["timer_active"] = False

                    existing = sb_select("users", f"email=eq.{urllib.parse.quote(state['temp_email'])}")
                    if not existing:
                        ins = sb_insert("users", {"email": state["temp_email"], "username": state["temp_name"]})
                        user_row = ins[0]
                    else:
                        user_row = existing[0]

                    state["user"] = user_row
                    page.client_storage.set("chat_jhc_email", user_row["email"])
                    show_contacts_screen()
                except Exception:
status_text.value = "Invalid or expired OTP code."
verify_btn.disabled = False
verify_btn.text = "Verify & Enter Chat"
page.update()
threading.Thread(target=verify_thread, daemon=True).start()
verify_btn = ft.ElevatedButton("Verify & Enter Chat", bgcolor=BLUE_PRIMARY, color="white", width=320, height=46, on_click=handle_verify)
def countdown_worker():
while state["timer_active"]:
rem = int(state["otp_expiry"] - time.time())
if rem <= 0:
timer_text.value = "OTP Expired!"
timer_text.color = DANGER
verify_btn.disabled = True
page.update()
break
mins, secs = divmod(rem, 60)
timer_text.value = f"Time remaining: {mins:02d}:{secs:02d}"
page.update()
time.sleep(1)
threading.Thread(target=countdown_worker, daemon=True).start()
card = ft.Container(
bgcolor=ASH_SIDEBAR,
padding=24,
margin=20,
border_radius=16,
content=ft.Column(
horizontal_alignment=ft.CrossAxisAlignment.CENTER,
spacing=12,
controls=[
ft.Text("Verify Email", size=26, weight=ft.FontWeight.BOLD, color=BLUE_PRIMARY),
ft.Text(f"Code sent to {state['temp_email']}", color=TEXT_MUTED, size=13),
timer_text,
otp_field,
status_text,
verify_btn,
ft.TextButton("Back / Resend OTP", on_click=lambda _: show_auth_screen()),
],
),
)
page.add(ft.Container(expand=True, alignment=ft.alignment.center, content=card))
page.update()
# ---------------- 3. CONTACTS SCREEN ----------------
contacts_list = ft.ListView(expand=True, spacing=8, padding=12)
def refresh_contacts():
if not state["user"]:
return
try:
users = sb_select("users", f"email=neq.{urllib.parse.quote(state['user']['email'])}")
u_hash = json.dumps([(u["email"], u["username"], u.get("avatar_url"), u.get("bio")) for u in users])
if u_hash == state["last_users_hash"]:
return
state["last_users_hash"] = u_hash
contacts_list.controls.clear()
for u in users:
contacts_list.controls.append(
ft.Container(
bgcolor=ASH_SIDEBAR,
padding=12,
border_radius=12,
on_click=lambda _, peer=u: show_chat_screen(peer),
content=ft.Row(
spacing=12,
controls=[
render_avatar(u.get("avatar_url"), u["username"], 44),
ft.Column(
expand=True,
spacing=2,
controls=[
ft.Text(u["username"], weight=ft.FontWeight.BOLD, size=15, color=TEXT_COLOR),
ft.Text(u.get("bio") or u["email"], size=12, color=TEXT_MUTED, max_lines=1),
],
),
],
),
)
)
page.update()
except Exception:
pass
def start_sync_loop():
if state["sync_active"]:
return
state["sync_active"] = True
def loop():
while state["sync_active"] and state["user"]:
refresh_contacts()
if state["peer"]:
refresh_messages()
time.sleep(3)
threading.Thread(target=loop, daemon=True).start()
def show_contacts_screen():
state["peer"] = None
state["last_users_hash"] = ""
page.controls.clear()
header = ft.Container(
bgcolor=ASH_SIDEBAR,
padding=ft.padding.symmetric(horizontal=14, vertical=12),
content=ft.Row(
alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
controls=[
ft.Row(
spacing=10,
controls=[
render_avatar(state["user"].get("avatar_url"), state["user"]["username"], 40),
ft.Column(
spacing=1,
controls=[
ft.Text("Chat JHC", weight=ft.FontWeight.BOLD, size=18, color=BLUE_PRIMARY),
ft.Text(state["user"]["username"], size=12, color=TEXT_MUTED),
],
),
],
),
ft.IconButton(icon=ft.Icons.SETTINGS, icon_color=TEXT_COLOR, bgcolor=ASH_BUBBLE, on_click=lambda _: show_settings_screen()),
],
),
)
page.add(ft.Column(expand=True, spacing=0, controls=[header, contacts_list]))
page.update()
refresh_contacts()
start_sync_loop()
# ---------------- 4. CHAT SCREEN ----------------
messages_list = ft.ListView(expand=True, spacing=8, padding=12, auto_scroll=True)
def refresh_messages():
if not state["user"] or not state["peer"]:
return
try:
me = urllib.parse.quote(state["user"]["email"])
other = urllib.parse.quote(state["peer"]["email"])
or_filter = f"or=(and(sender_email.eq.{me},receiver_email.eq.{other}),and(sender_email.eq.{other},receiver_email.eq.{me}))&order=created_at.asc"
msgs = sb_select("messages", or_filter)
m_hash = json.dumps([m["id"] for m in msgs])
if m_hash == state["last_msg_hash"]:
return
state["last_msg_hash"] = m_hash
messages_list.controls.clear()
for m in msgs:
is_me = m["sender_email"] == state["user"]["email"]
msg_type = m.get("msg_type") or "text"
file_url = m.get("file_url")
if msg_type == "image" and file_url:
inner = ft.Image(src=file_url, width=210, border_radius=10, fit=ft.ImageFit.CONTAIN)
elif msg_type == "audio" and file_url:
inner = ft.TextButton(
f"▶ Play Voice Note ({m.get('file_name') or 'audio'})",
style=ft.ButtonStyle(color="white"),
on_click=lambda _, u=file_url: page.launch_url(u),
)
elif msg_type == "file" and file_url:
inner = ft.TextButton(
f"📎 {m.get('file_name') or 'Open Attachment'}",
style=ft.ButtonStyle(color="white"),
on_click=lambda _, u=file_url: page.launch_url(u),
)
else:
inner = ft.Text(m.get("content", ""), color="white" if is_me else TEXT_COLOR, size=14)
bubble = ft.Container(
bgcolor=BLUE_PRIMARY if is_me else ASH_BUBBLE,
padding=ft.padding.symmetric(horizontal=13, vertical=9),
border_radius=14,
content=inner,
)
messages_list.controls.append(
ft.Row(alignment=ft.MainAxisAlignment.END if is_me else ft.MainAxisAlignment.START, controls=[bubble])
)
page.update()
except Exception:
pass
def show_chat_screen(peer):
state["peer"] = peer
state["last_msg_hash"] = ""
page.controls.clear()
msg_input = ft.TextField(hint_text="Type a message...", expand=True, bgcolor=ASH_BG, border_color="#3F4147", border_radius=12)
def send_text(e):
text = (msg_input.value or "").strip()
if not text or not state["peer"]:
return
msg_input.value = ""
page.update()
def post_thread():
try:
sb_insert("messages", {
"sender_email": state["user"]["email"],
"receiver_email": state["peer"]["email"],
"content": text,
"msg_type": "text",
})
refresh_messages()
except Exception:
pass
threading.Thread(target=post_thread, daemon=True).start()
msg_input.on_submit = send_text
def pick_chat_file(e):
state["upload_mode"] = "chat"
file_picker.pick_files(allow_multiple=False)
header = ft.Container(
bgcolor=ASH_SIDEBAR,
padding=ft.padding.symmetric(horizontal=10, vertical=10),
content=ft.Row(
spacing=10,
controls=[
ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=TEXT_COLOR, on_click=lambda _: show_contacts_screen()),
render_avatar(peer.get("avatar_url"), peer["username"], 38),
ft.Column(
expand=True,
spacing=1,
controls=[
ft.Text(peer["username"], weight=ft.FontWeight.BOLD, size=15, color=TEXT_COLOR),
ft.Text(peer.get("bio") or peer["email"], size=11, color=TEXT_MUTED, max_lines=1),
],
),
],
),
)
input_bar = ft.Container(
bgcolor=ASH_SIDEBAR,
padding=10,
content=ft.Row(
spacing=8,
controls=[
ft.IconButton(icon=ft.Icons.ADD, icon_color="white", bgcolor=ASH_BUBBLE, on_click=pick_chat_file),
msg_input,
ft.IconButton(icon=ft.Icons.SEND, icon_color="white", bgcolor=BLUE_PRIMARY, on_click=send_text),
],
),
)
page.add(ft.Column(expand=True, spacing=0, controls=[header, messages_list, input_bar]))
page.update()
refresh_messages()
# ---------------- 5. SETTINGS SCREEN ----------------
def show_settings_screen(notice=""):
state["peer"] = None
page.controls.clear()
name_box = ft.TextField(label="Display Name", value=state["user"].get("username", ""), bgcolor=ASH_SIDEBAR)
bio_box = ft.TextField(label="About / Bio", value=state["user"].get("bio") or "", bgcolor=ASH_SIDEBAR)
info_text = ft.Text(notice, color="#38BDF8", size=13)
def pick_avatar(e):
state["upload_mode"] = "avatar"
file_picker.pick_files(allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)
def save_profile(e):
new_name = (name_box.value or "").strip()
new_bio = (bio_box.value or "").strip()
if not new_name:
return
try:
sb_update("users", f"email=eq.{urllib.parse.quote(state['user']['email'])}", {"username": new_name, "bio": new_bio})
state["user"]["username"] = new_name
state["user"]["bio"] = new_bio
info_text.value = "Profile saved!"
page.update()
except Exception as ex:
info_text.value = f"Error: {ex}"
page.update()
def do_logout(e):
state["sync_active"] = False
state["user"] = None
page.client_storage.remove("chat_jhc_email")
show_auth_screen()
header = ft.Container(
bgcolor=ASH_SIDEBAR,
padding=ft.padding.symmetric(horizontal=10, vertical=10),
content=ft.Row(
spacing=10,
controls=[
ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=TEXT_COLOR, on_click=lambda _: show_contacts_screen()),
ft.Text("Profile Settings", weight=ft.FontWeight.BOLD, size=17, color=TEXT_COLOR),
],
),
)
body = ft.Container(
padding=20,
content=ft.Column(
horizontal_alignment=ft.CrossAxisAlignment.CENTER,
spacing=14,
controls=[
render_avatar(state["user"].get("avatar_url"), state["user"]["username"], 90),
ft.ElevatedButton("Upload New Profile Pic", bgcolor=ASH_BUBBLE, color="white", width=260, on_click=pick_avatar),
name_box,
bio_box,
info_text,
ft.ElevatedButton("Save Profile", bgcolor=BLUE_PRIMARY, color="white", width=320, height=44, on_click=save_profile),
ft.ElevatedButton("Logout", bgcolor=DANGER, color="white", width=320, height=44, on_click=do_logout),
],
),
)
page.add(ft.Column(expand=True, spacing=0, controls=[header, body]))
page.update()
# ---------------- STARTUP AUTO-LOGIN ----------------
saved_email = page.client_storage.get("chat_jhc_email")
if saved_email:
try:
existing = sb_select("users", f"email=eq.{urllib.parse.quote(saved_email)}")
if existing:
state["user"] = existing[0]
show_contacts_screen()
return
except Exception:
pass
show_auth_screen()
ft.app(target=main)
