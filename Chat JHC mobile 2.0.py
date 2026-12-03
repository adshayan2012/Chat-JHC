<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="theme-color" content="#1E1F22" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <title>Chat JHC</title>
  <script src="https://jsdelivr.net"></script>
  <style>
    :root {
      --ash-bg: #2B2D31;
      --ash-sidebar: #1E1F22;
      --ash-bubble: #383A40;
      --blue-primary: #2563EB;
      --blue-hover: #1D4ED8;
      --text-color: #F3F4F6;
      --text-muted: #9CA3AF;
      --danger: #EF4444;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      -webkit-tap-highlight-color: transparent;
    }

    body {
      background-color: var(--ash-bg);
      color: var(--text-color);
      height: 100dvh;
      display: flex;
      justify-content: center;
      overflow: hidden;
    }

    .app-container {
      width: 100%;
      max-width: 480px;
      height: 100dvh;
      background-color: var(--ash-bg);
      display: flex;
      flex-direction: column;
      position: relative;
      box-shadow: 0 0 25px rgba(0,0,0,0.4);
    }

    .screen {
      display: none;
      flex-direction: column;
      height: 100%;
      width: 100%;
    }

    .screen.active {
      display: flex;
    }

    /* Auth & OTP Screens */
    .center-card {
      margin: auto 20px;
      background-color: var(--ash-sidebar);
      padding: 28px 22px;
      border-radius: 16px;
      text-align: center;
    }

    .brand-title {
      color: var(--blue-primary);
      font-size: 30px;
      font-weight: 800;
      margin-bottom: 6px;
    }

    .subtitle {
      color: var(--text-muted);
      font-size: 14px;
      margin-bottom: 22px;
    }

    input[type="text"], input[type="email"] {
      width: 100%;
      padding: 13px 14px;
      margin-bottom: 12px;
      border-radius: 10px;
      border: 1px solid #3F4147;
      background-color: var(--ash-bg);
      color: var(--text-color);
      font-size: 15px;
      outline: none;
    }

    input:focus {
      border-color: var(--blue-primary);
    }

    .btn {
      width: 100%;
      padding: 13px;
      border: none;
      border-radius: 10px;
      background-color: var(--blue-primary);
      color: white;
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
      transition: background 0.15s;
    }

    .btn:active {
      background-color: var(--blue-hover);
    }

    .btn:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .btn-secondary {
      background-color: var(--ash-bubble);
      margin-top: 10px;
    }

    .btn-danger {
      background-color: var(--danger);
      margin-top: 10px;
    }

    .status-msg {
      font-size: 13px;
      margin-bottom: 12px;
      min-height: 18px;
      color: var(--danger);
    }

    .timer-text {
      color: #38BDF8;
      font-weight: 700;
      font-size: 15px;
      margin-bottom: 14px;
    }

    /* Top Header */
    .header {
      background-color: var(--ash-sidebar);
      padding: 12px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid #2F3136;
      min-height: 60px;
    }

    .header-left {
      display: flex;
      align-items: center;
      gap: 10px;
      overflow: hidden;
    }

    .icon-btn {
      background: var(--ash-bubble);
      border: none;
      color: var(--text-color);
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
    }

    /* Avatars */
    .avatar {
      width: 42px;
      height: 42px;
      border-radius: 50%;
      object-fit: cover;
      background-color: var(--blue-primary);
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 17px;
      color: white;
      flex-shrink: 0;
    }

    .avatar-lg {
      width: 88px;
      height: 88px;
      font-size: 32px;
      margin: 0 auto 14px auto;
    }

    /* Contacts List */
    .scroll-area {
      flex: 1;
      overflow-y: auto;
      padding: 12px;
    }

    .contact-item {
      display: flex;
      align-items: center;
      gap: 12px;
      background-color: var(--ash-sidebar);
      padding: 12px 14px;
      border-radius: 12px;
      margin-bottom: 10px;
      cursor: pointer;
    }

    .contact-item:active {
      background-color: var(--ash-bubble);
    }

    .contact-info {
      overflow: hidden;
    }

    .contact-name {
      font-weight: 700;
      font-size: 15px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .contact-bio {
      font-size: 12px;
      color: var(--text-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      margin-top: 2px;
    }

    /* Chat Messages */
    .messages-area {
      flex: 1;
      overflow-y: auto;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .bubble {
      max-width: 78%;
      padding: 10px 14px;
      border-radius: 14px;
      font-size: 14.5px;
      line-height: 1.4;
      word-wrap: break-word;
    }

    .bubble.me {
      align-self: flex-end;
      background-color: var(--blue-primary);
      color: white;
      border-bottom-right-radius: 4px;
    }

    .bubble.other {
      align-self: flex-start;
      background-color: var(--ash-bubble);
      color: var(--text-color);
      border-bottom-left-radius: 4px;
    }

    .chat-img {
      max-width: 100%;
      border-radius: 10px;
      margin-top: 4px;
      display: block;
      cursor: pointer;
    }

    .file-link {
      color: #93C5FD;
      text-decoration: underline;
      font-weight: 600;
      display: inline-block;
      margin-top: 4px;
    }

    .bubble.me .file-link {
      color: #FFFFFF;
    }

    audio {
      max-width: 220px;
      height: 36px;
      margin-top: 4px;
    }

    /* Input Bar */
    .input-bar {
      background-color: var(--ash-sidebar);
      padding: 10px;
      display: flex;
      align-items: center;
      gap: 8px;
      border-top: 1px solid #2F3136;
    }

    .input-bar input[type="text"] {
      margin-bottom: 0;
      padding: 10px 12px;
      flex: 1;
    }

    .action-btn {
      background-color: var(--ash-bubble);
      border: none;
      color: white;
      padding: 10px 12px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 14px;
      cursor: pointer;
      flex-shrink: 0;
    }

    .send-btn {
      background-color: var(--blue-primary);
    }

    .recording {
      background-color: var(--danger) !important;
    }
  </style>
</head>
<body>
  <div class="app-container">

    <!-- 1. AUTH SCREEN -->
    <div id="auth-screen" class="screen active">
      <div class="center-card">
        <div class="brand-title">Chat JHC</div>
        <div class="subtitle">Register or Login with Email OTP</div>
        <input type="text" id="name-input" placeholder="Your Display Name (For New Users)" />
        <input type="email" id="email-input" placeholder="Enter Email Address" />
        <div id="auth-status" class="status-msg"></div>
        <button id="send-otp-btn" class="btn" onclick="sendOTP()">Send OTP</button>
      </div>
    </div>

    <!-- 2. OTP SCREEN -->
    <div id="otp-screen" class="screen">
      <div class="center-card">
        <div class="brand-title">Verify Email</div>
        <div id="otp-sent-label" class="subtitle">Code sent to your email</div>
        <div id="timer-label" class="timer-text">Time remaining: 05:00</div>
        <input type="text" id="otp-input" placeholder="Enter 6-Digit OTP" maxlength="6" style="text-align:center; letter-spacing:4px; font-weight:700;" />
        <div id="otp-status" class="status-msg"></div>
        <button id="verify-otp-btn" class="btn" onclick="verifyOTP()">Verify & Enter Chat</button>
        <button class="btn btn-secondary" onclick="showScreen('auth-screen')">Back / Resend OTP</button>
      </div>
    </div>

    <!-- 3. CONTACTS SCREEN -->
    <div id="contacts-screen" class="screen">
      <div class="header">
        <div class="header-left">
          <div id="my-header-avatar"></div>
          <div>
            <div style="font-weight:800; color:var(--blue-primary); font-size:18px;">Chat JHC</div>
            <div id="my-header-name" style="font-size:12px; color:var(--text-muted);"></div>
          </div>
        </div>
        <button class="icon-btn" onclick="openSettings()">⚙ Settings</button>
      </div>
      <div id="contacts-list" class="scroll-area"></div>
    </div>

    <!-- 4. CHAT SCREEN -->
    <div id="chat-screen" class="screen">
      <div class="header">
        <div class="header-left">
          <button class="icon-btn" onclick="backToContacts()">←</button>
          <div id="chat-peer-avatar"></div>
          <div style="overflow:hidden;">
            <div id="chat-peer-name" style="font-weight:700; font-size:15px;"></div>
            <div id="chat-peer-bio" style="font-size:11px; color:var(--text-muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;"></div>
          </div>
        </div>
      </div>

      <div id="messages-list" class="messages-area"></div>

      <div class="input-bar">
        <input type="file" id="file-picker" style="display:none" onchange="uploadAttachment(event)" />
        <button class="action-btn" onclick="document.getElementById('file-picker').click()">+</button>
        <button id="mic-btn" class="action-btn" onclick="toggleVoiceRecord()">Mic</button>
        <input type="text" id="msg-input" placeholder="Type a message..." onkeydown="if(event.key==='Enter') sendTextMessage()" />
Send

← Back
Profile Settings





Upload New Profile Pic
Display Name
About / Bio
Save Profile
Logout

// ================= CONFIGURATION =================
const SUPABASE_URL = "YOUR_SUPABASE_PROJECT_URL";
const SUPABASE_KEY = "YOUR_SUPABASE_ANON_KEY";
// =================================================
const db = window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY);
let currentUser = null;
let selectedContact = null;
let tempEmail = "";
let tempName = "";
let otpExpiry = 0;
let timerInterval = null;
let syncInterval = null;
let lastMsgHash = "";
let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;
function showScreen(id) {
document.querySelectorAll(".screen").forEach(s => s.classList.remove("active"));
document.getElementById(id).classList.add("active");
}
function renderAvatarHTML(url, name, large = false) {
const cls = large ? "avatar avatar-lg" : "avatar";
if (url) {
return <img src="${url}" class="${cls}" alt="avatar" />;
}
const initial = (name || "?").charAt(0).toUpperCase();
return <div class="${cls}">${initial}</div>;
}
// Auto-Login Check
window.addEventListener("DOMContentLoaded", async () => {
const savedEmail = localStorage.getItem("chat_jhc_email");
if (savedEmail) {
const { data } = await db.from("users").select("*").eq("email", savedEmail);
if (data && data.length > 0) {
currentUser = data[0];
enterApp();
}
}
});
// 1. Send OTP via Supabase Auth
async function sendOTP() {
const email = document.getElementById("email-input").value.trim().toLowerCase();
const name = document.getElementById("name-input").value.trim();
const status = document.getElementById("auth-status");
const btn = document.getElementById("send-otp-btn");
if (!email.includes("@")) {
status.textContent = "Please enter a valid email address.";
return;
}
btn.disabled = true;
btn.textContent = "Sending OTP...";
status.textContent = "";
const { data: existing } = await db.from("users").select("*").eq("email", email);
if ((!existing || existing.length === 0) && !name) {
status.textContent = "New user! Please enter your Display Name above.";
btn.disabled = false;
btn.textContent = "Send OTP";
return;
}
const { error } = await db.auth.signInWithOtp({ email });
btn.disabled = false;
btn.textContent = "Send OTP";
if (error) {
status.textContent = error.message;
return;
}
tempEmail = email;
tempName = name || existing[0].username;
document.getElementById("otp-sent-label").textContent = Code sent to ${email};
document.getElementById("otp-status").textContent = "";
document.getElementById("verify-otp-btn").disabled = false;
showScreen("otp-screen");
startTimer();
}
function startTimer() {
clearInterval(timerInterval);
otpExpiry = Date.now() + 300000; // 5 minutes
timerInterval = setInterval(() => {
const rem = Math.floor((otpExpiry - Date.now()) / 1000);
const timerEl = document.getElementById("timer-label");
if (rem <= 0) {
clearInterval(timerInterval);
timerEl.textContent = "OTP Expired!";
timerEl.style.color = "#EF4444";
document.getElementById("verify-otp-btn").disabled = true;
return;
}
const m = String(Math.floor(rem / 60)).padStart(2, "0");
const s = String(rem % 60).padStart(2, "0");
timerEl.textContent = Time remaining: ${m}:${s};
}, 1000);
}
// 2. Verify OTP
async function verifyOTP() {
const token = document.getElementById("otp-input").value.trim();
const status = document.getElementById("otp-status");
if (token.length < 6) {
status.textContent = "Enter the 6-digit code from your email.";
return;
}
const { error } = await db.auth.verifyOtp({
email: tempEmail,
token: token,
type: "email"
});
if (error) {
status.textContent = "Invalid or expired OTP.";
return;
}
clearInterval(timerInterval);
const { data: existing } = await db.from("users").select("*").eq("email", tempEmail);
if (!existing || existing.length === 0) {
const { data: inserted } = await db.from("users").insert({
email: tempEmail,
username: tempName
}).select();
currentUser = inserted[0];
} else {
currentUser = existing[0];
}
localStorage.setItem("chat_jhc_email", currentUser.email);
enterApp();
}
function enterApp() {
updateMyHeader();
loadContacts();
showScreen("contacts-screen");
clearInterval(syncInterval);
syncInterval = setInterval(() => {
loadContacts();
if (selectedContact) loadMessages();
}, 3000);
}
function updateMyHeader() {
document.getElementById("my-header-avatar").innerHTML = renderAvatarHTML(currentUser.avatar_url, currentUser.username);
document.getElementById("my-header-name").textContent = currentUser.username;
}
// 3. Load Contacts
async function loadContacts() {
if (!currentUser) return;
const { data: users } = await db.from("users").select("*").neq("email", currentUser.email);
if (!users) return;
const list = document.getElementById("contacts-list");
list.innerHTML = users.map(u => <div class="contact-item" onclick='openChat(${JSON.stringify(u).replace(/'/g, "&#39;")})'> ${renderAvatarHTML(u.avatar_url, u.username)} <div class="contact-info"> <div class="contact-name">${u.username}</div> <div class="contact-bio">${u.bio || u.email}</div> </div> </div>).join("");
}
// 4. Open & Load Chat
function openChat(user) {
selectedContact = user;
lastMsgHash = "";
document.getElementById("chat-peer-avatar").innerHTML = renderAvatarHTML(user.avatar_url, user.username);
document.getElementById("chat-peer-name").textContent = user.username;
document.getElementById("chat-peer-bio").textContent = user.bio || user.email;
showScreen("chat-screen");
loadMessages();
}
function backToContacts() {
selectedContact = null;
showScreen("contacts-screen");
}
async function loadMessages() {
if (!selectedContact || !currentUser) return;
const me = currentUser.email;
const other = selectedContact.email;
const { data: msgs } = await db.from("messages")
.select("*")
.or(and(sender_email.eq.${me},receiver_email.eq.${other}),and(sender_email.eq.${other},receiver_email.eq.${me}))
.order("created_at", { ascending: true });
if (!msgs) return;
const hash = JSON.stringify(msgs.map(m => m.id));
if (hash === lastMsgHash) return;
lastMsgHash = hash;
const area = document.getElementById("messages-list");
area.innerHTML = msgs.map(m => {
const isMe = m.sender_email === me;
const cls = isMe ? "bubble me" : "bubble other";
const type = m.msg_type || "text";
if (type === "image" && m.file_url) {
return <div class="${cls}"><img src="${m.file_url}" class="chat-img" onclick="window.open('${m.file_url}','_blank')" /></div>;
}
if (type === "audio" && m.file_url) {
return <div class="${cls}"><div style="font-size:12px;">Voice Message</div><audio controls src="${m.file_url}"></audio></div>;
}
if (type === "file" && m.file_url) {
return <div class="${cls}"><a href="${m.file_url}" target="_blank" class="file-link">📎 ${m.file_name || "Download File"}</a></div>;
}
return <div class="${cls}">${escapeHTML(m.content)}</div>;
}).join("");
area.scrollTop = area.scrollHeight;
}
function escapeHTML(str) {
return (str || "").replace(/[&<>'"]/g, tag => ({
"&": "&", "<": "<", ">": ">", "'": "'", '"': """
}[tag]));
}
async function sendTextMessage() {
const input = document.getElementById("msg-input");
const text = input.value.trim();
if (!text || !selectedContact) return;
input.value = "";
await db.from("messages").insert({
sender_email: currentUser.email,
receiver_email: selectedContact.email,
content: text,
msg_type: "text"
});
loadMessages();
}
// Upload Photo / PDF / File
async function uploadAttachment(event) {
const file = event.target.files[0];
if (!file || !selectedContact) return;
const ext = file.name.split(".").pop().toLowerCase();
const isImg = ["png", "jpg", "jpeg", "gif", "webp"].includes(ext);
const path = ${Date.now()}_${file.name.replace(/\s+/g, "_")};
const { error } = await db.storage.from("chat-media").upload(path, file);
if (error) {
alert("Upload failed: " + error.message);
return;
}
const { data: pub } = db.storage.from("chat-media").getPublicUrl(path);
await db.from("messages").insert({
sender_email: currentUser.email,
receiver_email: selectedContact.email,
content: file.name,
msg_type: isImg ? "image" : "file",
file_url: pub.publicUrl,
file_name: file.name
});
event.target.value = "";
loadMessages();
}
// Record & Send Voice Note
async function toggleVoiceRecord() {
const btn = document.getElementById("mic-btn");
if (!isRecording) {
try {
const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
mediaRecorder = new MediaRecorder(stream);
audioChunks = [];
mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
mediaRecorder.onstop = async () => {
const blob = new Blob(audioChunks, { type: "audio/webm" });
const path = voice_${Date.now()}.webm;
const { error } = await db.storage.from("chat-media").upload(path, blob);
if (!error) {
const { data: pub } = db.storage.from("chat-media").getPublicUrl(path);
await db.from("messages").insert({
sender_email: currentUser.email,
receiver_email: selectedContact.email,
content: "Voice Message",
msg_type: "audio",
file_url: pub.publicUrl,
file_name: path
});
loadMessages();
}
};
mediaRecorder.start();
isRecording = true;
btn.textContent = "Stop";
btn.classList.add("recording");
} catch (err) {
alert("Microphone permission denied or unavailable.");
}
} else {
mediaRecorder.stop();
isRecording = false;
btn.textContent = "Mic";
btn.classList.remove("recording");
}
}
// 5. Settings & Profile Pic
function openSettings() {
document.getElementById("settings-avatar-preview").innerHTML = renderAvatarHTML(currentUser.avatar_url, currentUser.username, true);
document.getElementById("settings-name").value = currentUser.username || "";
document.getElementById("settings-bio").value = currentUser.bio || "";
document.getElementById("settings-status").textContent = "";
showScreen("settings-screen");
}
async function uploadAvatar(event) {
const file = event.target.files[0];
if (!file) return;
const status = document.getElementById("settings-status");
status.textContent = "Uploading profile photo...";
const path = avatar_${currentUser.email.replace(/[^a-z0-9]/gi, "_")}_${Date.now()}.png;
const { error } = await db.storage.from("chat-media").upload(path, file);
if (error) {
status.textContent = "Upload error: " + error.message;
return;
}
const { data: pub } = db.storage.from("chat-media").getPublicUrl(path);
await db.from("users").update({ avatar_url: pub.publicUrl }).eq("email", currentUser.email);
currentUser.avatar_url = pub.publicUrl;
document.getElementById("settings-avatar-preview").innerHTML = renderAvatarHTML(currentUser.avatar_url, currentUser.username, true);
updateMyHeader();
status.textContent = "Profile picture updated!";
}
async function saveProfile() {
const newName = document.getElementById("settings-name").value.trim();
const newBio = document.getElementById("settings-bio").value.trim();
if (!newName) return;
await db.from("users").update({ username: newName, bio: newBio }).eq("email", currentUser.email);
currentUser.username = newName;
currentUser.bio = newBio;
updateMyHeader();
document.getElementById("settings-status").textContent = "Profile saved!";
}
function logout() {
localStorage.removeItem("chat_jhc_email");
clearInterval(syncInterval);
currentUser = null;
selectedContact = null;
showScreen("auth-screen");
}