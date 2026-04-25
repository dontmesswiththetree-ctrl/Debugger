from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
import hashlib
import sqlite3
import re
from datetime import datetime

app = FastAPI()

# Database
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, password TEXT, trials INTEGER DEFAULT 12)''')
    c.execute('''CREATE TABLE IF NOT EXISTS analyses 
                 (id INTEGER PRIMARY KEY, username TEXT, timestamp TEXT, log_snippet TEXT, results TEXT)''')
    conn.commit()
    conn.close()

init_db()

sessions = {}

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

class HelixDebugger:
    def __init__(self):
        self.patterns = {
            "memory_leak": re.compile(r"(memory.*leak|alloc.*fail|heap.*corrupt|OutOfMemory)", re.IGNORECASE),
            "desync": re.compile(r"(desync|sync.*error|replication.*fail)", re.IGNORECASE),
            "crash": re.compile(r"(NullReference|IndexOutOfRange|Exception|crash|fatal)", re.IGNORECASE),
            "race_condition": re.compile(r"(race|thread|concurrent|deadlock)", re.IGNORECASE),
            "network_spike": re.compile(r"(timeout|connection.*lost|high.*latency)", re.IGNORECASE)
        }

    def analyze(self, log_text):
        findings = {}
        for bug_type, pattern in self.patterns.items():
            matches = pattern.findall(log_text)
            if matches:
                findings[bug_type] = len(matches)
        return findings

debugger = HelixDebugger()

# ====================== ROUTES ======================

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html>
    <head><meta charset="UTF-8"><script src="https://cdn.tailwindcss.com"></script></head>
    <body class="bg-zinc-950 text-white min-h-screen flex items-center justify-center">
        <div class="max-w-md w-full mx-4 bg-zinc-900 rounded-3xl p-8 text-center">
            <h1 class="text-4xl font-bold text-cyan-400 mb-2">Helix Debugger</h1>
            <p class="text-zinc-400 mb-8">AI-Powered Game Server Log Analyzer</p>
            <a href="/login" class="block w-full bg-cyan-500 hover:bg-cyan-600 py-4 rounded-3xl font-semibold text-xl mb-4">Login</a>
            <a href="/register" class="block w-full bg-zinc-800 hover:bg-zinc-700 py-4 rounded-3xl font-semibold text-xl">Create Account</a>
        </div>
    </body>
    </html>
    """

# Login, Register, Dashboard, Analyze, Upgrade routes (same clean structure as last version)

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    user = request.cookies.get("user")
    if not user or user not in sessions:
        return RedirectResponse("/login", status_code=303)
    
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT trials FROM users WHERE username=?", (user,))
    trials = c.fetchone()[0]
    conn.close()

    return f"""
    <!DOCTYPE html>
    <html><head><meta charset="UTF-8"><script src="https://cdn.tailwindcss.com"></script></head>
    <body class="bg-zinc-950 text-white">
        <div class="max-w-2xl mx-auto p-8">
            <h1 class="text-4xl font-bold text-cyan-400 mb-2">Welcome, {user}</h1>
            <p class="mb-8">Trials left: <span class="text-4xl font-mono text-cyan-300">{trials}</span></p>
            
            <form action="/analyze" method="post">
                <textarea name="log" rows="12" placeholder="Paste your server log here..." 
                          class="w-full bg-zinc-900 p-6 rounded-3xl text-white font-mono text-sm"></textarea>
                <button type="submit" class="mt-6 w-full bg-cyan-500 py-5 rounded-3xl font-semibold text-xl">Analyze Log</button>
            </form>
            
            <a href="/upgrade" class="mt-8 block text-center bg-zinc-800 hover:bg-zinc-700 py-4 rounded-3xl">Upgrade → Unlimited Analyses</a>
        </div>
    </body></html>
    """

# (The rest of the routes — /login, /register, /analyze, /upgrade — are identical to the clean version I gave you last time)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
