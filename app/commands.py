import datetime as dt
import os
import re
import subprocess
import sys
import webbrowser
from pathlib import Path


class IntentRouter:
    def __init__(self):
        self.patterns = [
            (re.compile(r"^open (?P<target>.+)$"), self.open_target),
            (re.compile(r"^search( for)? (?P<query>.+)$"), self.search_web),
            (re.compile(r"^what(?:'s| is) the time|time$", re.I), self.tell_time),
            (re.compile(r"^what(?:'s| is) the date|date$", re.I), self.tell_date),
            (re.compile(r"^exit|quit|stop$", re.I), self.exit_app),
        ]

    def handle(self, text):
        t = text.strip().lower()
        for pattern, func in self.patterns:
            m = pattern.search(t)
            if m:
                return func(**m.groupdict())
        return self.fallback(t)

    def open_target(self, target):
        t = target.strip().lower()
        if t in {"notepad", "note pad"}:
            subprocess.Popen(["notepad.exe"])
            return "Opening Notepad"
        if t in {"calculator", "calc"}:
            subprocess.Popen(["calc.exe"])
            return "Opening Calculator"
        if t.startswith("http://") or t.startswith("https://"):
            webbrowser.open(t)
            return "Opening website"
        if "." in t and not t.endswith((".com", ".org", ".net")):
            path = Path(target).expanduser()
            if path.exists():
                os.startfile(str(path))
                return "Opening file"
        if " " not in t and "." not in t:
            webbrowser.open(f"https://www.{t}.com")
            return f"Opening {t}"
        webbrowser.open(f"https://www.google.com/search?q={target}")
        return "Searching"

    def search_web(self, query):
        q = query.strip()
        webbrowser.open(f"https://www.google.com/search?q={q}")
        return "Searching"

    def tell_time(self):
        now = dt.datetime.now().strftime("%I:%M %p")
        return f"The time is {now}"

    def tell_date(self):
        today = dt.datetime.now().strftime("%A, %B %d, %Y")
        return f"Today is {today}"

    def exit_app(self):
        os._exit(0)

    def fallback(self, text):
        webbrowser.open(f"https://www.google.com/search?q={text}")
        return "I am not sure. Searching the web"
