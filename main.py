import flet as ft
import smtplib
import random
import threading
import time
import json
import os
import webbrowser
import subprocess
import io
import urllib.request
from tkinter import filedialog
from email.message import EmailMessage
from supabase import create_client, Client

# ================= CONFIGURATION =================
SUPABASE_URL = "https://rbrffwvwkyhfijplfkez.supabase.co"
SUPABASE_KEY = "sb_publishable_4EBghX9Dzj7XssRibimVQg_CvEguXik"
# =================================================

from PIL import Image, ImageDraw
import sounddevice as sd
import numpy as np
import wave

# ================= CONFIGURATION =================
SUPABASE_URL = "https://rbrffwvwkyhfijplfkez.supabase.co"
SUPABASE_KEY = "sb_publishable_4EBghX9Dzj7XssRibimVQg_CvEguXik"
SENDER_GMAIL = "adshayanshan@gmail.com"
GMAIL_APP_PASSWORD = "hukk rnef lxat nqaq"
# =================================================

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

ASH_BG = "#2B2D31"
ASH_SIDEBAR = "#1E1F22"
ASH_BUBBLE = "#383A40"
BLUE_PRIMARY = "#2563EB"
BLUE_HOVER = "#1D4ED8"
TEXT_COLOR = "#F3F4F6"
SESSION_FILE = "chat_jhc_session.json"

ctk.set_appearance_mode("dark")


def make_circle_avatar(img_pil, size=40):
    img = img_pil.resize((size, size), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)
    result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    result.paste(img, (0, 0), mask)
    return result


class ChatJHCApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Chat JHC")
        self.geometry("920x600")
        self.configure(fg_color=ASH_BG)
        try:
            self.iconbitmap("logo.ico")
        except Exception:
            pass

        self.current_user = None
        self.selected_contact = None
        self.generated_otp = None
        self.otp_expiry_time = 0
        self.timer_running = False
        self.temp_user_data = {}
        self.recording = False
        self.audio_frames = []
        self.image_cache = {}
        self.avatar_cache = {}
        self.last_msg_hash = ""
        self.last_users_hash = ""

        if os.path.exists(SESSION_FILE):
            try:
                with open(SESSION_FILE, "r") as f:
                    saved = json.load(f)
                res = supabase.table("users").select("*").eq("email", saved["email"]).execute()
                if res.data:
                    self.current_user = res.data[0]
                    self.show_chat_screen()
                    return
            except Exception:
                pass

        self.show_auth_screen()

    def clear_window(self):
        self.timer_running = False
        for widget in self.winfo_children():
            widget.destroy()

    def save_session(self, user_data):
        try:
            with open(SESSION_FILE, "w") as f:
                json.dump({"email": user_data["email"]}, f)
        except Exception:
            pass

    def logout(self):
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)
        self.current_user = None
        self.selected_contact = None
        self.show_auth_screen()

    def get_avatar(self, url, username, size=36):
        key = f"{url}_{size}"
        if key in self.avatar_cache:
            return self.avatar_cache[key]
        try:
            if url:
                req = urllib.request.urlopen(url, timeout=4)
                img = Image.open(io.BytesIO(req.read()))
                circ = make_circle_avatar(img, size)
                ctk_img = ctk.CTkImage(light_image=circ, dark_image=circ, size=(size, size))
                self.avatar_cache[key] = ctk_img
                return ctk_img
        except Exception:
            pass
        # Default Blue Circle Initial Avatar
        img = Image.new("RGBA", (size, size), (37, 99, 235, 255))
        circ = make_circle_avatar(img, size)
        ctk_img = ctk.CTkImage(light_image=circ, dark_image=circ, size=(size, size))
        self.avatar_cache[key] = ctk_img
        return ctk_img

    # ---------------- 1. AUTH SCREEN ----------------
    def show_auth_screen(self):
        self.clear_window()
        frame = ctk.CTkFrame(self, fg_color=ASH_SIDEBAR, corner_radius=12)
        frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.48, relheight=0.68)

        ctk.CTkLabel(frame, text="Chat JHC", font=("Arial", 28, "bold"), text_color=BLUE_PRIMARY).pack(pady=(30, 5))
        ctk.CTkLabel(frame, text="Register or Login with Gmail OTP", text_color=TEXT_COLOR).pack(pady=(0, 20))

        self.name_entry = ctk.CTkEntry(frame, placeholder_text="Your Display Name (For New Users)", width=270, height=38)
        self.name_entry.pack(pady=10)

        self.email_entry = ctk.CTkEntry(frame, placeholder_text="Enter Gmail Address", width=270, height=38)
        self.email_entry.pack(pady=10)

        self.status_label = ctk.CTkLabel(frame, text="", text_color="#EF4444", wraplength=320)
        self.status_label.pack(pady=5)

        self.send_btn = ctk.CTkButton(
            frame, text="Send OTP", fg_color=BLUE_PRIMARY, hover_color=BLUE_HOVER,
            width=270, height=40, command=self.handle_send_otp
        )
        self.send_btn.pack(pady=15)

    def handle_send_otp(self):
        email = self.email_entry.get().strip().lower()
        name = self.name_entry.get().strip()

        if not email.endswith("@gmail.com"):
            self.status_label.configure(text="Please enter a valid @gmail.com address.", text_color="#EF4444")
            return

        self.send_btn.configure(state="disabled", text="Checking...")
        self.status_label.configure(text="Connecting & sending OTP...", text_color=TEXT_COLOR)
        threading.Thread(target=self.process_otp_thread, args=(email, name), daemon=True).start()

    def process_otp_thread(self, email, name):
        try:
            existing = supabase.table("users").select("*").eq("email", email).execute()
            if not existing.data and not name:
                self.after(0, lambda: self.reset_auth_btn("New user! Please enter your Display Name above."))
                return

            username = name if name else existing.data[0]["username"]
            otp = str(random.randint(100000, 999999))

            msg = EmailMessage()
            msg.set_content(f"Your Chat JHC verification code is: {otp}\n\nThis code expires in 5 minutes.")
            msg["Subject"] = "Chat JHC - Verification OTP (5 Min Limit)"
            msg["From"] = SENDER_GMAIL
            msg["To"] = email

            clean_password = GMAIL_APP_PASSWORD.replace(" ", "")
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                smtp.login(SENDER_GMAIL, clean_password)
                smtp.send_message(msg)

            self.generated_otp = otp
            self.otp_expiry_time = time.time() + 300
            self.temp_user_data = {"email": email, "username": username}
            self.after(0, self.show_otp_screen)
        except Exception as e:
            err_msg = str(e)
            self.after(0, lambda: self.reset_auth_btn(f"Error: {err_msg}"))

    def reset_auth_btn(self, error_text):
        self.send_btn.configure(state="normal", text="Send OTP")
        self.status_label.configure(text=error_text, text_color="#EF4444")

    # ---------------- 2. OTP SCREEN ----------------
    def show_otp_screen(self):
        self.clear_window()
        frame = ctk.CTkFrame(self, fg_color=ASH_SIDEBAR, corner_radius=12)
        frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.48, relheight=0.62)

        ctk.CTkLabel(frame, text="Verify Gmail", font=("Arial", 24, "bold"), text_color=BLUE_PRIMARY).pack(pady=(25, 5))
        ctk.CTkLabel(frame, text=f"Code sent to {self.temp_user_data['email']}", text_color=TEXT_COLOR).pack(pady=2)

        self.timer_label = ctk.CTkLabel(frame, text="Time remaining: 05:00", font=("Arial", 14, "bold"), text_color="#38BDF8")
        self.timer_label.pack(pady=(5, 10))

        self.otp_entry = ctk.CTkEntry(frame, placeholder_text="Enter 6-Digit OTP", width=220, height=40, justify="center")
        self.otp_entry.pack(pady=10)

        self.otp_status = ctk.CTkLabel(frame, text="", text_color="#EF4444")
        self.otp_status.pack(pady=5)

        self.verify_btn = ctk.CTkButton(
            frame, text="Verify & Enter Chat", fg_color=BLUE_PRIMARY, hover_color=BLUE_HOVER,
            width=220, height=40, command=self.verify_otp
        )
        self.verify_btn.pack(pady=8)

        ctk.CTkButton(
            frame, text="Back / Resend OTP", fg_color="transparent", hover_color=ASH_BUBBLE,
            width=160, height=30, command=self.show_auth_screen
        ).pack(pady=5)

        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        if not self.timer_running:
            return
        remaining = int(self.otp_expiry_time - time.time())
        if remaining <= 0:
            self.timer_label.configure(text="OTP Expired!", text_color="#EF4444")
            self.otp_status.configure(text="5-minute limit reached. Go back to request a new OTP.")
            self.verify_btn.configure(state="disabled")
            self.generated_otp = None
            return
        mins, secs = divmod(remaining, 60)
        self.timer_label.configure(text=f"Time remaining: {mins:02d}:{secs:02d}")
        self.after(1000, self.update_timer)

    def verify_otp(self):
        if time.time() > self.otp_expiry_time or not self.generated_otp:
            self.otp_status.configure(text="OTP expired! Click Back / Resend OTP.")
            return
        if self.otp_entry.get().strip() == self.generated_otp:
            self.timer_running = False
            email = self.temp_user_data["email"]
            existing = supabase.table("users").select("*").eq("email", email).execute()
            if not existing.data:
                res = supabase.table("users").insert(self.temp_user_data).execute()
                self.current_user = res.data[0]
            else:
                self.current_user = existing.data[0]
            self.save_session(self.current_user)
            self.show_chat_screen()
        else:
            self.otp_status.configure(text="Invalid OTP. Try again.")

    # ---------------- 3. SETTINGS POPUP ----------------
    def open_settings_window(self):
        win = ctk.CTkToplevel(self)
        win.title("Chat JHC - Profile Settings")
        win.geometry("420x460")
        win.configure(fg_color=ASH_SIDEBAR)
        win.grab_set()

        ctk.CTkLabel(win, text="Profile Settings", font=("Arial", 22, "bold"), text_color=BLUE_PRIMARY).pack(pady=(20, 10))

        # Current Avatar Preview
        avatar_img = self.get_avatar(self.current_user.get("avatar_url"), self.current_user["username"], size=90)
        self.settings_avatar_lbl = ctk.CTkLabel(win, text="", image=avatar_img)
        self.settings_avatar_lbl.pack(pady=8)

        self.settings_status = ctk.CTkLabel(win, text="", text_color="#38BDF8", font=("Arial", 12))
        self.settings_status.pack(pady=2)

        def change_profile_pic():
            path = filedialog.askopenfilename(
                title="Select Profile Picture",
                filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")]
            )
            if not path:
                return
            self.settings_status.configure(text="Uploading photo...", text_color="#38BDF8")
            threading.Thread(target=self._upload_avatar_thread, args=(path, win), daemon=True).start()

        ctk.CTkButton(
            win, text="Upload New Profile Pic", fg_color=ASH_BUBBLE, hover_color=BLUE_HOVER,
            width=200, height=34, command=change_profile_pic
        ).pack(pady=6)

        ctk.CTkLabel(win, text="Display Name", text_color="#9CA3AF", anchor="w").pack(pady=(12, 2))
        name_box = ctk.CTkEntry(win, width=260, height=36)
        name_box.insert(0, self.current_user["username"])
        name_box.pack(pady=2)

        ctk.CTkLabel(win, text="About / Status", text_color="#9CA3AF", anchor="w").pack(pady=(10, 2))
        bio_box = ctk.CTkEntry(win, placeholder_text="Hey there! I am using Chat JHC.", width=260, height=36)
        if self.current_user.get("bio"):
            bio_box.insert(0, self.current_user["bio"])
        bio_box.pack(pady=2)

        def save_profile_details():
            new_name = name_box.get().strip()
            new_bio = bio_box.get().strip()
            if not new_name:
                self.settings_status.configure(text="Name cannot be empty!", text_color="#EF4444")
                return
            supabase.table("users").update({"username": new_name, "bio": new_bio}).eq("email", self.current_user["email"]).execute()
            self.current_user["username"] = new_name
            self.current_user["bio"] = new_bio
            self.my_name_lbl.configure(text=new_name)
            self.settings_status.configure(text="Profile saved!", text_color="#22C55E")

        ctk.CTkButton(
            win, text="Save Changes", fg_color=BLUE_PRIMARY, hover_color=BLUE_HOVER,
            width=260, height=38, command=save_profile_details
        ).pack(pady=(18, 8))

    def _upload_avatar_thread(self, path, win):
        try:
            ext = os.path.splitext(path)[1].lower()
            storage_name = f"avatars/{self.current_user['email'].replace('@', '_')}_{int(time.time())}{ext}"
            with open(path, "rb") as f:
                data = f.read()
            supabase.storage.from_("chat-media").upload(storage_name, data)
            public_url = supabase.storage.from_("chat-media").get_public_url(storage_name)

            supabase.table("users").update({"avatar_url": public_url}).eq("email", self.current_user["email"]).execute()
            self.current_user["avatar_url"] = public_url
            self.avatar_cache.clear()

            new_big = self.get_avatar(public_url, self.current_user["username"], size=90)
            new_small = self.get_avatar(public_url, self.current_user["username"], size=36)

            def update_ui():
                self.settings_avatar_lbl.configure(image=new_big)
                self.my_avatar_lbl.configure(image=new_small)
                self.settings_status.configure(text="Profile picture updated!", text_color="#22C55E")

            self.after(0, update_ui)
        except Exception as e:
            self.after(0, lambda: self.settings_status.configure(text=f"Upload failed: {e}", text_color="#EF4444"))

    # ---------------- 4. MAIN CHAT SCREEN ----------------
    def show_chat_screen(self):
        self.clear_window()
        self.last_msg_hash = ""
        self.last_users_hash = ""

        sidebar = ctk.CTkFrame(self, fg_color=ASH_SIDEBAR, width=270, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Top Profile & Settings Bar
        top_bar = ctk.CTkFrame(sidebar, fg_color=ASH_BUBBLE, corner_radius=8)
        top_bar.pack(fill="x", padx=8, pady=10)

        my_av = self.get_avatar(self.current_user.get("avatar_url"), self.current_user["username"], size=36)
        self.my_avatar_lbl = ctk.CTkLabel(top_bar, text="", image=my_av)
        self.my_avatar_lbl.pack(side="left", padx=(8, 6), pady=8)

        self.my_name_lbl = ctk.CTkLabel(top_bar, text=self.current_user["username"], font=("Arial", 14, "bold"), text_color=TEXT_COLOR)
        self.my_name_lbl.pack(side="left", pady=8)

        ctk.CTkButton(
            top_bar, text="Settings", fg_color=BLUE_PRIMARY, hover_color=BLUE_HOVER,
            width=65, height=28, font=("Arial", 11, "bold"), command=self.open_settings_window
        ).pack(side="right", padx=8, pady=8)

        ctk.CTkLabel(sidebar, text="ALL CONTACTS", font=("Arial", 11, "bold"), text_color="#9CA3AF", anchor="w").pack(fill="x", padx=12, pady=(4, 2))

        self.contacts_scroll = ctk.CTkScrollableFrame(sidebar, fg_color="transparent")
        self.contacts_scroll.pack(fill="both", expand=True, padx=5, pady=5)

        ctk.CTkButton(
            sidebar, text="Logout", fg_color="#DC2626", hover_color="#B91C1C",
            height=30, command=self.logout
        ).pack(fill="x", padx=10, pady=10)

        # Right Chat Area
        chat_area = ctk.CTkFrame(self, fg_color=ASH_BG, corner_radius=0)
        chat_area.pack(side="right", fill="both", expand=True)

        header_frame = ctk.CTkFrame(chat_area, fg_color=ASH_SIDEBAR, height=55, corner_radius=0)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        self.header_avatar_lbl = ctk.CTkLabel(header_frame, text="")
        self.header_avatar_lbl.pack(side="left", padx=(15, 8))

        self.chat_header = ctk.CTkLabel(
            header_frame, text="Select a contact to start chatting", font=("Arial", 15, "bold"),
            text_color=TEXT_COLOR, anchor="w"
        )
        self.chat_header.pack(side="left", fill="x")

        self.messages_scroll = ctk.CTkScrollableFrame(chat_area, fg_color=ASH_BG)
        self.messages_scroll.pack(fill="both", expand=True, padx=15, pady=10)

        # Bottom Input Bar
        input_bar = ctk.CTkFrame(chat_area, fg_color=ASH_SIDEBAR, height=62, corner_radius=0)
        input_bar.pack(fill="x", side="bottom")

        ctk.CTkButton(
            input_bar, text="+ File", fg_color=ASH_BUBBLE, hover_color=BLUE_HOVER,
            width=65, height=40, command=self.pick_and_send_file
        ).pack(side="left", padx=(12, 5), pady=10)

        self.mic_btn = ctk.CTkButton(
            input_bar, text="Mic", fg_color=ASH_BUBBLE, hover_color="#DC2626",
            width=55, height=40, command=self.toggle_voice_record
        )
        self.mic_btn.pack(side="left", padx=5, pady=10)

        self.msg_entry = ctk.CTkEntry(input_bar, placeholder_text="Type a message...", height=40)
        self.msg_entry.pack(side="left", fill="x", expand=True, padx=8, pady=10)
        self.msg_entry.bind("<Return>", lambda event: self.send_text_message())

        ctk.CTkButton(
            input_bar, text="Send", fg_color=BLUE_PRIMARY, hover_color=BLUE_HOVER,
            width=75, height=40, command=self.send_text_message
        ).pack(side="right", padx=(5, 12), pady=10)

        threading.Thread(target=self.sync_loop, daemon=True).start()

    def load_contacts(self):
        users = supabase.table("users").select("*").neq("email", self.current_user["email"]).execute().data
        users_hash = str([(u["email"], u["username"], u.get("avatar_url"), u.get("bio")) for u in users]) + str(self.selected_contact["email"] if self.selected_contact else "")
        if users_hash == self.last_users_hash:
            return
        self.last_users_hash = users_hash

        for widget in self.contacts_scroll.winfo_children():
            widget.destroy()

        for user in users:
            is_selected = self.selected_contact and self.selected_contact["email"] == user["email"]
            btn_color = BLUE_PRIMARY if is_selected else ASH_BUBBLE
            av = self.get_avatar(user.get("avatar_url"), user["username"], size=32)

            btn = ctk.CTkButton(
                self.contacts_scroll, text=f"  {user['username']}", image=av, compound="left",
                fg_color=btn_color, hover_color=BLUE_HOVER, anchor="w", height=44,
                command=lambda u=user: self.select_contact(u)
            )
            btn.pack(fill="x", pady=4)

    def select_contact(self, user):
        self.selected_contact = user
        self.last_msg_hash = ""
        self.last_users_hash = ""
        av = self.get_avatar(user.get("avatar_url"), user["username"], size=36)
        self.header_avatar_lbl.configure(image=av)
        bio_text = f"  •  {user['bio']}" if user.get("bio") else ""
        self.chat_header.configure(text=f"{user['username']}{bio_text}")
        self.load_contacts()
        self.load_messages()

    def load_messages(self):
        if not self.selected_contact:
            return
        me = self.current_user["email"]
        other = self.selected_contact["email"]

        msgs = supabase.table("messages").select("*").or_(
            f"and(sender_email.eq.{me},receiver_email.eq.{other}),and(sender_email.eq.{other},receiver_email.eq.{me})"
        ).order("created_at").execute().data

        msg_hash = str([m["id"] for m in msgs])
        if msg_hash == self.last_msg_hash:
            return
        self.last_msg_hash = msg_hash

        for widget in self.messages_scroll.winfo_children():
            widget.destroy()

        for m in msgs:
            is_me = m["sender_email"] == me
            bubble_color = BLUE_PRIMARY if is_me else ASH_BUBBLE
            align = "e" if is_me else "w"
            mtype = m.get("msg_type") or "text"
            furl = m.get("file_url")
            fname = m.get("file_name") or "Attachment"

            if mtype == "image" and furl:
                self.render_image_bubble(furl, bubble_color, align)
            elif mtype == "audio" and furl:
                btn = ctk.CTkButton(
                    self.messages_scroll, text=f"Play Voice Note ({fname})",
                    fg_color=bubble_color, hover_color=BLUE_HOVER, corner_radius=12,
                    command=lambda u=furl: threading.Thread(target=self.play_audio_url, args=(u,), daemon=True).start()
                )
                btn.pack(anchor=align, pady=4)
            elif mtype == "file" and furl:
                btn = ctk.CTkButton(
                    self.messages_scroll, text=f"File: {fname} (Click to Open)",
                    fg_color=bubble_color, hover_color=BLUE_HOVER, corner_radius=12,
                    command=lambda u=furl: webbrowser.open(u)
                )
                btn.pack(anchor=align, pady=4)
            else:
                lbl = ctk.CTkLabel(
                    self.messages_scroll, text=m["content"], fg_color=bubble_color,
                    text_color=TEXT_COLOR, corner_radius=12, padx=12, pady=8, wraplength=400
                )
                lbl.pack(anchor=align, pady=4)

    def render_image_bubble(self, url, bubble_color, align):
        try:
            if url not in self.image_cache:
                req = urllib.request.urlopen(url, timeout=5)
                img = Image.open(io.BytesIO(req.read()))
                img.thumbnail((240, 240))
                self.image_cache[url] = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            ctk_img = self.image_cache[url]
            btn = ctk.CTkButton(
                self.messages_scroll, text="", image=ctk_img, fg_color=bubble_color,
                hover_color=BLUE_HOVER, corner_radius=10, command=lambda u=url: webbrowser.open(u)
            )
            btn.pack(anchor=align, pady=4)
        except Exception:
            lbl = ctk.CTkLabel(self.messages_scroll, text="[Photo - Click to View]", fg_color=bubble_color, corner_radius=12, padx=12, pady=8)
            lbl.pack(anchor=align, pady=4)

    def send_text_message(self):
        text = self.msg_entry.get().strip()
        if not text or not self.selected_contact:
            return
        self.msg_entry.delete(0, "end")
        supabase.table("messages").insert({
            "sender_email": self.current_user["email"],
            "receiver_email": self.selected_contact["email"],
            "content": text,
            "msg_type": "text"
        }).execute()
        self.last_msg_hash = ""
        self.load_messages()

    def pick_and_send_file(self):
        if not self.selected_contact:
            return
        filepath = filedialog.askopenfilename(title="Select Photo, PDF, or File")
        if not filepath:
            return
        threading.Thread(target=self.upload_and_send_thread, args=(filepath,), daemon=True).start()

    def upload_and_send_thread(self, filepath, forced_type=None):
        try:
            filename = os.path.basename(filepath)
            ext = os.path.splitext(filename)[1].lower()
            storage_path = f"{int(time.time())}_{filename}"

            with open(filepath, "rb") as f:
                file_bytes = f.read()

            supabase.storage.from_("chat-media").upload(storage_path, file_bytes)
            public_url = supabase.storage.from_("chat-media").get_public_url(storage_path)

            if forced_type:
                mtype = forced_type
            elif ext in [".png", ".jpg", ".jpeg", ".gif", ".webp"]:
                mtype = "image"
            else:
                mtype = "file"

            supabase.table("messages").insert({
                "sender_email": self.current_user["email"],
                "receiver_email": self.selected_contact["email"],
                "content": f"[{mtype.upper()}] {filename}",
                "msg_type": mtype,
                "file_url": public_url,
                "file_name": filename
            }).execute()

            self.last_msg_hash = ""
            self.after(0, self.load_messages)
        except Exception as e:
            print("Upload error:", e)

    def toggle_voice_record(self):
        if not self.selected_contact:
            return
        if not self.recording:
            self.recording = True
            self.audio_frames = []
            self.mic_btn.configure(text="Stop", fg_color="#DC2626")
            threading.Thread(target=self.record_audio_worker, daemon=True).start()
        else:
            self.recording = False
            self.mic_btn.configure(text="Mic", fg_color=ASH_BUBBLE)

    def record_audio_worker(self):
        fs = 16000
        def callback(indata, frames, time_info, status):
            if self.recording:
                self.audio_frames.append(indata.copy())

        with sd.InputStream(samplerate=fs, channels=1, dtype="int16", callback=callback):
            while self.recording:
                time.sleep(0.1)

        if self.audio_frames:
            audio_data = np.concatenate(self.audio_frames, axis=0)
            wav_path = f"voice_{int(time.time())}.wav"
            with wave.open(wav_path, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(fs)
                wf.writeframes(audio_data.tobytes())
            self.upload_and_send_thread(wav_path, forced_type="audio")
            if os.path.exists(wav_path):
                os.remove(wav_path)

    def play_audio_url(self, url):
        try:
            temp_wav = f"play_{int(time.time())}.wav"
            urllib.request.urlretrieve(url, temp_wav)
            with wave.open(temp_wav, "rb") as wf:
                fs = wf.getframerate()
                frames = wf.readframes(wf.getnframes())
                audio_np = np.frombuffer(frames, dtype=np.int16)
            sd.play(audio_np, fs)
            sd.wait()
            if os.path.exists(temp_wav):
                os.remove(temp_wav)
        except Exception as e:
            webbrowser.open(url)

    def sync_loop(self):
        while True:
            try:
                self.after(0, self.load_contacts)
                if self.selected_contact:
                    self.after(0, self.load_messages)
            except Exception:
                pass
            time.sleep(3)


if __name__ == "__main__":
    app = ChatJHCApp()
    app.mainloop()
