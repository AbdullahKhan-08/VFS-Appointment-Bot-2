# VFS Appointment Bot 🤖 (Angola → Brazil & Portugal)

A powerful, stealthy robotic automation framework built to actively secure Visa appointments at VFS Global for applicants routing from **Angola** to **Brazil** and **Portugal**.

## ✨ Features
- **Headless Stealth Bypassing**: Uses Playwright Native Chrome integrations dynamically hooking up to existing local browser sessions, allowing seamless bypassing of Cloudflare and VFS Turnstile loops.
- **Automated Form Auto-filling**: Extracts Applicant profiles locally and injects them securely and natively into advanced Angular components.
- **SQLite Database Support**: Zero-install true relational data structure locally storing and migrating your Applicant Profiles robustly. 
- **UI Dashboard**: Ships with its own custom modern React Dashboard frontend equipped with local logging tracking capabilities.
- **Notifications**: Connects into Twilio SDK and native Telegram BOT frameworks to message you immediately upon booking success!

## 🚀 Installation

Clone this repository:
```bash
git clone https://github.com/AbdullahKhan-08/VFS-Appointment-Bot-2.git
cd VFS-Appointment-Bot-2
```

Ensure you have your environment built properly:
```bash
# Install Python backend dependencies
pip install playwright playwright-stealth twilio tqdm flask flask_cors
playwright install

# Install Frontend dashboard requirements
cd dashboard
npm install
```

## ⚙️ Running the Bot

This project is separated into a beautiful Web UI and a headless Automation Backend.

**1. Boot the Database Backend Python Server:**
```bash
cd dashboard
python api_server.py
```

**2. Boot the GUI Dashboard:**
```bash
cd dashboard
npm start
```

Open `http://localhost:3000` to interact with your applicant profiles, track logs, and initialize the Playwright tracking sessions.

## ⚠️ Notes
- VFS portals frequently limit sessions and drop timeouts. The bot actively waits up to `3 Minutes` for you to enter OTP bypass logic on initial login checkpoints. 
- If Cloudflare heavily blocks your local IP address, please inject Proxy configurations to rotate safely.

## 📝 Disclaimer
This script is provided as-is and is not affiliated with VFS Global. It's your responsibility to ensure you're complying with VFS Global's terms when automating queries. Website structures (especially Angular components) evolve frequently and require ongoing DOM locator maintenance.
