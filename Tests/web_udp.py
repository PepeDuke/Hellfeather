"""The browser version, live: a local server and a real Chrome over WebTransport.

    python Tests/web_udp.py [--shown] [--pictures FOLDER] [--only NAME ...]

Needs the web build packaged (build.ps1 -Platform web -Profile release) and the
debug server. The page is served with the headers the real site sends. Checks:

  play     registers, plays, goes to Act II, leaves to her characters
  kept     "Stay logged in" lets her in again after the page is reloaded, and
           the browser keeps a token but never her password
  hidden   a tab in the background stays connected
  rightkey the wrong-key check's other half
  wrongkey a server with another key never gets her password
  origin   a page from another site is refused
  together a browser and a Windows client (hidden) meet, make a party and part
  renew    the running server takes a renewed certificate
  itch     the itch.io zip, embedded in another site as itch.io does: online,
           scrolled out of view, logging in from the login window, saves back
           after a wipe, and a browser that refuses storage to embedded pages
  window   the login window takes its code only from the game that opened it,
           and the server only from our own login page
  url      away from localhost, the page's URL can't give the game arguments
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import zipfile

import hub_visibility_udp
from account_mail_udp import MailServer, code_of
from multiplayer_udp import CLIENT_EXE, ROOT, SERVER_EXE, wait_for_port

sys.path.insert(0, str(ROOT.parent / "Quaxel-Engine/Tools/Web"))
from chrome import Browser  # noqa: E402
import serve  # noqa: E402

SITE = ROOT / ".duck/build/web/wasm64/release/site"
PASSWORD = "feathers and ash"
ENTER = """enter Ember
wait until playing max 120s
wait 2s
"""
PLAY = "login register\n" + ENTER + """net report in-play
walk to fire ravenford within 2.5 max 60s
click on fire ravenford until open waypoints max 20s
mouse free
click on ui waypoint tab 2 max 5s
wait 1s
click on ui waypoint the pilgrims' encampment until travelling max 15s
wait until not travelling max 120s
wait until playing max 60s
expect realm Thornmere
wait 3s
net report at-camp
wait 2s
leave
check loggedin
wait 2s
net report menu
end
"""
KEPT = "wait until loggedin max 60s\n" + ENTER + "net report kept\nend\n"
HIDDEN = "login register\n" + ENTER + "net report before\nwait 25s\nnet report after\nend\n"
WRONG = "login register\nend\n"


# How much check_party slows the browser down.
SLOWER = 6


def openssl():
    found = shutil.which("openssl")
    for place in ("C:/Program Files/Git/mingw64/bin/openssl.exe", "C:/Program Files/Git/usr/bin/openssl.exe"):
        found = found or (place if Path(place).is_file() else None)
    if not found:
        sys.exit("openssl is needed for the test certificate; Git for Windows has one")
    return found


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Rig:
    """A server that takes browsers, and the site beside it."""

    def __init__(self, tmp, exe, origin=None, confirm=False):
        self.tmp, self.web_port, self.origin = tmp, free_port(), origin
        self.site = serve.server(SITE, 0, f"https://127.0.0.1:{self.web_port}", quiet=True)
        threading.Thread(target=self.site.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.site.server_port}/"
        self.pages = serve.server(ROOT / "Web", 0, f"https://127.0.0.1:{self.web_port}", quiet=True)
        threading.Thread(target=self.pages.serve_forever, daemon=True).start()
        self.login = f"http://127.0.0.1:{self.pages.server_port}/login/"
        self.make_certificate()
        made = subprocess.run([exe, "--make-secrets", tmp / "secrets"], cwd=ROOT, text=True, capture_output=True, timeout=60, check=True)
        self.key = re.search(r"SERVER_PUBLIC_KEY=(\S+)", made.stdout).group(1)
        self.mail = MailServer()
        self.out = (tmp / "server.log").open("w")
        self.process = subprocess.Popen(
            [exe, "--bind", "127.0.0.1", "--port", "0", "--seed", "7", "--port-file", tmp / "port", "--records", tmp / "records",
             "--accounts", tmp / "accounts", "--registrations-per-day", "9", "--secrets", tmp / "secrets", "--area-test-act-two",
             "--mail-port", str(self.mail.port), "--mail-from", "noreply@hellfeather.net",
             "--web-port", str(self.web_port), "--web-cert", tmp / "web.crt", "--web-key", tmp / "web.key",
             "--login-origin", self.login.removesuffix("/login/"), "--web-origin", origin or self.url.rstrip("/"), *(["--confirm-email"] if confirm else [])], cwd=ROOT, stdout=self.out, stderr=subprocess.STDOUT)
        self.port = wait_for_port(tmp / "port", 90)
        try:
            Browser.wait(lambda: "web: listening" in self.log(), 30, "the server's web port")
        except TimeoutError as error:
            text = self.log()
            self.close()
            raise RuntimeError(f"{error}\n{text[-1500:]}")
        self.certificate = re.search(r"web: listening.*certificate (\S+)", self.log()).group(1)

    def make_certificate(self):
        subprocess.run([openssl(), "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes",
                        "-keyout", self.tmp / "web.key", "-out", self.tmp / "web.crt", "-days", "13", "-subj", "/CN=127.0.0.1",
                        "-addext", "subjectAltName=IP:127.0.0.1"], check=True, capture_output=True, timeout=30)

    def log(self):
        return (self.tmp / "server.log").read_text(encoding="utf-8", errors="replace")

    def close(self):
        self.process.kill()
        self.process.wait(timeout=15)
        self.out.close()
        for site in (self.site, self.pages):
            site.shutdown()
            site.server_close()

    def start(self, page, script, key=None, extra=()):
        """Opens the game with a shot script and the test user in its storage."""
        page.go(self.url + "launch.json")
        user = f"TEST_EMAIL=ember@example.com\nTEST_USER=Ember\nTEST_PASSWORD={PASSWORD}\n"
        for name, text in (("/test/run.qshot", script), ("/test/user.env", user)):
            page.run(f"localStorage.setItem('quaxel/Hellfeather/{name}', '{base64.b64encode(text.encode()).decode()}')")
        args = ["--connect", "127.0.0.1", "--port", str(self.port), "--web-port", str(self.web_port), "--web-cert-hash",
                self.certificate, "--server-key", key or self.key, "--test-user", "/test/user.env", "--live",
                "--shot-file", "/test/run.qshot", *extra]
        from urllib.parse import urlencode
        page.log.clear()
        page.go(self.url + "?" + urlencode([("arg", a) for a in args]))


def finish(page, needs, seconds, during=None):
    """Waits for the game to close itself after its script, then checks its log."""
    deadline = time.monotonic() + seconds
    while "closed (" not in (page.run("document.querySelector('#status-text')?.textContent") or ""):
        text = "\n".join(page.log)
        if re.search(r"Rendering failed|EXCEPTION|Aborted|SHOT_FAIL|Shot failed", text):
            raise RuntimeError("the game failed")
        if time.monotonic() > deadline:
            raise TimeoutError(f"not done after {seconds} s")
        if during:
            during(text)
        time.sleep(0.5)
    text = "\n".join(page.log)
    for need in needs:
        if need not in text:
            raise RuntimeError(f"the game's log lacks {need!r}")
    broken = [line for line in page.log if "Content Security Policy" in line]
    if broken:
        raise RuntimeError("the page broke its own policy: " + broken[0])
    return text


def check_play(page, rig, pictures):
    seen = set()

    def look(text):
        for label in ("in-play", "at-camp", "menu"):
            if f"NET_REPORT {label}" in text and label not in seen:
                seen.add(label)
                if pictures:
                    page.picture(pictures / f"web-{label}.png")

    rig.start(page, PLAY)
    text = finish(page, ["NET_REPORT in-play", "NET_REPORT at-camp", "TRIP_TIMING to=Thornmere", "NET_REPORT menu"], 420, look)
    print(*[line for line in text.splitlines() if line.startswith(("NET_REPORT", "TRIP_TIMING"))], sep="\n")


def check_kept(page, rig, pictures):
    # After play: same browser, same account, no login command.
    rig.start(page, "login remember\nnet report ticked\nend\n")
    finish(page, ["NET_REPORT ticked"], 60)
    rig.start(page, KEPT)
    finish(page, ["NET_REPORT kept"], 200)
    stored = page.run("JSON.stringify(Object.entries(localStorage).filter(([k]) => !k.includes('/test/')))")
    for name, value in json.loads(stored):
        plain = base64.b64decode(value) if name.startswith("quaxel/") else value.encode()
        assert PASSWORD.encode() not in plain and PASSWORD.encode("utf-16-le") not in plain, f"{name} holds her password"
    assert PASSWORD not in rig.log(), "the server logged her password"


def check_hidden(page, rig, pictures):
    # A tab in the background says it is hidden and gets no animation frames.
    # Headless Chrome has no such tab, so the page's own frames are cut off.
    page.call("Page.addScriptToEvaluateOnNewDocument", source=
              "{ const real = window.requestAnimationFrame.bind(window);"
              "window.requestAnimationFrame = f => real(t => { if (window.framesCut) window.framesLost = (window.framesLost || 0) + 1; else f(t); }); }")
    rig.start(page, HIDDEN)

    def hide(text):
        if "NET_REPORT before" in text and not getattr(rig, "hid", False):
            rig.hid = True
            page.run("window.framesCut = true; Object.defineProperty(document, 'hidden', {get: () => true}); window.dispatchEvent(new Event('blur'));"
                     "document.dispatchEvent(new Event('visibilitychange')); 1")
    text = finish(page, ["NET_REPORT after"], 240, hide)
    assert page.run("window.framesLost > 0"), "the page never lost its frames, so this proved nothing"


def check_wrongkey(page, rig, pictures):
    # The same script gets in with the right key (check_rightkey), so only the
    # key can stop it here.
    joined = rig.log().count("joined: client")
    rig.start(page, WRONG, key="11" * 32)
    Browser.wait(lambda: rig.log().count("joined: client") > joined, 40, "the page to reach the server")
    time.sleep(12)
    assert "closed (" not in page.run("document.querySelector('#status-text').textContent")
    assert not accounts(rig), "an account was made through a server with the wrong key"


def check_rightkey(page, rig, pictures):
    rig.start(page, WRONG)
    finish(page, [], 60)
    assert accounts(rig), "the right key did not register her either"


def accounts(rig):
    """The server's accounts, from its own database."""
    with sqlite3.connect(f"file:{(rig.tmp / 'records/ledger.db').as_posix()}?mode=ro", uri=True) as db:
        table = next(n for (n,) in db.execute("select name from sqlite_master where type='table'") if "account" in n.lower())
        return db.execute(f"select count(*) from {table}").fetchone()[0]


def check_url(page, rig, pictures):
    # The same page under a name that isn't localhost: its URL gives nothing.
    page.go(rig.url + "launch.json")
    page.run("1")
    code = (SITE / next(p.name for p in SITE.glob("browser-*.js"))).read_text(encoding="utf-8")
    start = code.index("async launchArguments(")
    body = code[start:code.index("\n    },", start) + 6].replace("location.hostname", "place").replace("location.search", "search")
    ask = ("(async () => { const place = %s, search = '?arg=--connect&arg=evil.example';"
           "return JSON.stringify(await ({" + body + "}).launchArguments()); })()")
    assert json.loads(page.run(ask % "'hellfeather.net'")) == [], "a link can choose the server"
    assert json.loads(page.run(ask % "'localhost.evil.example'")) == [], "a lookalike name counts as this computer"
    assert json.loads(page.run(ask % "'localhost'")) == ["--connect", "evil.example"]


def check_together(page, rig, pictures):
    # The whole two-player run of hub_visibility_udp.py, one of them in the browser.
    log = rig.tmp / "Ashen"
    (rig.tmp / "Ashen.env").write_text(f"TEST_EMAIL=ashen@example.com\nTEST_USER=Ashen\nTEST_PASSWORD={PASSWORD}\n")
    (rig.tmp / "Ashen.qshot").write_text(hub_visibility_udp.script("Ashen", "d"))
    with log.open("w") as out:
        windows = subprocess.Popen([CLIENT_EXE, "--connect", "127.0.0.1", "--port", str(rig.port), "--server-key", rig.key,
                                    "--test-user", rig.tmp / "Ashen.env", "--live", "--shot-file", rig.tmp / "Ashen.qshot",
                                    "--hidden"], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
    seen = set()

    def look(text):
        if pictures and "NET_REPORT plaza" in text and not seen:
            seen.add("plaza")
            page.picture(pictures / "web-together.png")

    try:
        rig.start(page, hub_visibility_udp.script("Ember", "a"))
        text = finish(page, ["NET_REPORT waypoint"], 210, look)
        windows.wait(timeout=60)
        hub_visibility_udp.verify({"Ember": text, "Ashen": log.read_text(encoding="utf-8", errors="replace")})
    except Exception:
        print("--- Ashen", log.read_text(encoding="utf-8", errors="replace")[-2500:], sep="\n")
        raise
    finally:
        if windows.poll() is None:
            windows.kill()
            windows.wait(timeout=15)


def check_party(page, rig, pictures):
    # party_world_udp.py with the browser slowed to about 20 fps: it joins,
    # picks up what the other one dropped, travels, and leaves by the button.
    import party_world_udp
    log = rig.tmp / "Host"
    (rig.tmp / "Host.env").write_text(f"TEST_EMAIL=host@example.com\nTEST_USER=Host\nTEST_PASSWORD={PASSWORD}\n")
    (rig.tmp / "Host.qshot").write_text(party_world_udp.script("Ember"))
    with log.open("w") as out:
        windows = subprocess.Popen([CLIENT_EXE, "--connect", "127.0.0.1", "--port", str(rig.port), "--server-key", rig.key,
                                    "--test-user", rig.tmp / "Host.env", "--live", "--shot-file", rig.tmp / "Host.qshot",
                                    "--hidden"], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
    taken, clicks = set(), []

    def look(text):
        if "NET_REPORT shared" in text and "slow" not in taken:
            # The rest at full speed: a script's click is shorter than a slow frame.
            taken.add("slow")
            page.call("Emulation.setCPUThrottlingRate", rate=1)
        if "ok: dropped health potion" in text and "NET_REPORT shared" not in text:
            # Quick clicks by a real mouse, shorter than a frame. The potion
            # lies under its title by the fire both of them stand at.
            clicks.append(time.monotonic())
            at = dict(x=602 + 8 * (len(clicks) % 3), y=283)
            page.call("Input.dispatchMouseEvent", type="mouseMoved", **at)
            time.sleep(0.4)
            if pictures and len(clicks) == 1:
                page.picture(pictures / "web-party-click.png")
            page.call("Input.dispatchMouseEvent", type="mousePressed", button="left", clickCount=1, **at)
            time.sleep(0.02)
            page.call("Input.dispatchMouseEvent", type="mouseReleased", button="left", clickCount=1, **at)
            time.sleep(1)
        for label in ("friends", "ravenford", "camp"):
            if f"NET_REPORT {label}" in text and label not in taken:
                taken.add(label)
                if label == "ravenford":
                    # Slowed until a frame takes about 50 ms.
                    page.call("Emulation.setCPUThrottlingRate", rate=SLOWER)
                    page.run("window.__frames = 0; (function f() { window.__frames++; requestAnimationFrame(f) })()")
                    began, first = time.monotonic(), page.run("window.__frames")
                    time.sleep(2)
                    print(f"browser fps: {(page.run('window.__frames') - first) / (time.monotonic() - began):.0f}", flush=True)
                if pictures:
                    page.picture(pictures / f"web-party-{label}.png")

    try:
        rig.start(page, party_world_udp.script("Ashen", mouse=False))
        text = finish(page, ["NET_REPORT shared", "NET_REPORT alone"], 260, look)
        print(f"picked up after {len(clicks)} click(s)", flush=True)
        windows.wait(timeout=60)
        rtt = int(hub_visibility_udp.net_reports(text)["shared"]["rtt"])
        print(f"ping while slow: {rtt} ms", flush=True)
        assert rtt < 300, "packets wait in a slow browser"
        party_world_udp.verify({"Ember": log.read_text(encoding="utf-8", errors="replace"), "Ashen": text})
    except Exception:
        print("--- Ember", log.read_text(encoding="utf-8", errors="replace")[-2500:], sep="\n")
        raise
    finally:
        page.call("Emulation.setCPUThrottlingRate", rate=1)
        if windows.poll() is None:
            windows.kill()
            windows.wait(timeout=15)


def check_renew(page, rig, pictures):
    # The server takes a renewed certificate while it runs.
    before = rig.certificate
    rig.make_certificate()
    Browser.wait(lambda: "took the renewed certificate" in rig.log(), 90, "the new certificate")
    der = subprocess.run([openssl(), "x509", "-in", rig.tmp / "web.crt", "-outform", "DER"], check=True, capture_output=True).stdout
    rig.certificate = hashlib.sha256(der).hexdigest()
    assert rig.certificate != before
    rig.start(page, "login register\nnet report renewed\nend\n")
    finish(page, ["NET_REPORT renewed connected=1"], 60)


class ItchSite:
    """The itch.io zip on 127.0.0.1, and on localhost, another site, a page that embeds it."""

    # What itch.io gave its frame on 2026-12-22.
    ALLOW = ("autoplay; fullscreen *; geolocation; microphone; camera; midi; monetization; xr-spatial-tracking; gamepad; "
             "gyroscope; accelerometer; xr; cross-origin-isolated; web-share")

    def __init__(self):
        self.folder = tempfile.TemporaryDirectory(prefix="hf_itch_", ignore_cleanup_errors=True)
        with zipfile.ZipFile(SITE.parent / "Hellfeather-itch.zip") as archive:
            archive.extractall(self.folder.name)
        folder = self.folder.name

        class Handler(SimpleHTTPRequestHandler):
            extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".wasm": "application/wasm"}

            def __init__(self, *args):
                super().__init__(*args, directory=folder)

            def do_GET(self):
                if not self.path.startswith("/embed"):
                    return super().do_GET()
                page = (f'<!doctype html><body style="height:9000px"><iframe id="game_drop" width="1100" height="620" allow="{site.ALLOW}" '
                        f'allowfullscreen src="{site.url}launch.json"></iframe>').encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(page)))
                self.end_headers()
                self.wfile.write(page)

            def end_headers(self):
                # itch.io recognizes gzip by content, and has the browser unpack it.
                if self.path.endswith(".gz"):
                    self.send_header("Content-Encoding", "gzip")
                super().end_headers()

            def log_message(self, *args):
                pass

        site = self
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}/"
        self.outer = f"http://localhost:{self.server.server_port}/embed"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.folder.cleanup()


def fill(window, form, **values):
    """Fills in the login window's form, sends it and gives what it says."""
    for name, value in values.items():
        script = "field.checked = true" if value is True else f"field.value = {json.dumps(value)}"
        window.run(f"{{ const field = document.querySelector('#{form}').elements['{name}']; {script}; }} 1")
    window.run(f"document.querySelector('#{form} button').click(); 1")
    words = "document.querySelector('#said').textContent"
    Browser.wait(lambda: window.run(words) != "Please wait...", 30, "the login window's answer")
    return window.run(words)


def check_window(page, rig, pictures):
    code = "ab" * 32
    ask = f"{{quaxelMessage: '{rig.web_port} {code} login {rig.certificate}'}}"
    ready = "!document.querySelector('#login button').disabled"
    # Opened by a link: nothing to log in to.
    page.go(rig.login)
    assert "Open this window from the game" in page.run("document.querySelector('#said').textContent")
    # The site's other pages are cut off from their opener; this one can't be framed.
    opening = f"addEventListener('message', e => window.heard = [e.data, e.origin]); window.login = window.open({json.dumps(rig.login)}); 1"
    page.go(rig.url + "launch.json")
    page.run(opening)
    cut = page.window(rig.login)
    Browser.wait(lambda: "Open this window from the game" in cut.run("document.querySelector('#said').textContent"), 20, "the cut-off page")
    cut.run("window.close(); 1")
    # The page on itch.io isn't.
    page.go(rig.origin + "/launch.json")
    page.run(opening)
    window = page.window(rig.login)
    Browser.wait(lambda: page.run("window.heard?.[0]") == "quaxel-window-ready", 20, "the login page")
    # Its own page and a stranger's frame say the same words: neither is the opener.
    window.run(f"postMessage({ask}, '*'); 1")
    page.run(f"{{ const f = document.documentElement.appendChild(document.createElement('iframe')); f.srcdoc = '<script>1</scr' + 'ipt>'; }} 1")
    time.sleep(0.5)
    assert not window.run(ready), "it took a code from someone else"
    page.run(f"login.postMessage({{quaxelMessage: '99999 short login '}}, '*'); login.postMessage('{code}', '*'); 1")
    time.sleep(0.5)
    assert not window.run(ready), "it took something that is no code"
    page.run(f"login.postMessage({ask}, '*'); 1")
    Browser.wait(lambda: window.run(ready), 10, "the code")
    # The opener, on another address, can't read or listen in the window.
    reach = page.run("(() => { try { return 'in: ' + login.document.title; } catch (e) { return e.name; } })()")
    assert reach == "SecurityError", reach
    # No game waits with this code.
    answer = fill(window, "login", name="Ember", password=PASSWORD)
    assert "isn't waiting" in answer, answer
    # Only our own page gets in: not the game's, though it may play.
    refused = page.run("(async () => { const link = new WebTransport('https://127.0.0.1:%d/login', {serverCertificateHashes: [{algorithm: 'sha-256',"
                       "value: Uint8Array.from('%s'.match(/../g), x => parseInt(x, 16))}]}); link.closed.catch(() => {});"
                       "try { await link.ready; return 'in'; } catch { return 'refused'; } })()" % (rig.web_port, rig.certificate))
    assert refused == "refused"


def check_itch(page, rig, pictures):
    rig.url = rig.origin + "/"
    page.go(rig.url.replace("127.0.0.1", "localhost") + "embed")
    frame = page.frame(rig.url)
    extra = ("--login-page", rig.login)
    rig.start(frame, "login\n" + ENTER + "net report before\nwait 20s\nnet report after\nend\n", extra=extra)
    window = page.window(rig.login)
    Browser.wait(lambda: window.run("!document.querySelector('#login button').disabled"), 20, "the game's code")
    if pictures:
        window.picture(pictures / "web-login-window.png")
        page.picture(pictures / "web-itch-login.png")
    # A form that can't be right, a new account, and a login that is wrong.
    new = {"email": "ember@example.com", "name": "Ember", "password": PASSWORD, "again": PASSWORD}
    said = fill(window, "login", name="Ember", password="not her password")
    assert "Wrong user name" in said, said
    said = fill(window, "register", **new)
    assert "accept the Terms" in said, said
    assert accounts(rig) == 0
    if pictures:
        window.run("document.querySelector('#show-register').click(); 1")
        window.picture(pictures / "web-login-register.png")
    said = fill(window, "register", **new, terms=True)
    assert "code we emailed" in said, said
    assert accounts(rig) == 0
    said = fill(window, "confirm", code="ABCDEFGH")
    assert "wrong" in said, said
    if pictures:
        window.picture(pictures / "web-login-confirm.png")
    said = fill(window, "confirm", code=code_of(rig.mail.wait("Confirm your email for Hellfeather", 20)))
    assert "logged in" in said, said
    assert accounts(rig) == 1
    scrolled = []

    def scroll(text):
        if "NET_REPORT before" in text and not scrolled:
            if pictures:
                page.picture(pictures / "web-itch.png")
            page.run("scrollTo(0, 8000)")
            time.sleep(1)
            # An empty frame's clock is the browser's own, which the page doesn't replace.
            frame.run("{ const clock = document.body.appendChild(document.createElement('iframe')).contentWindow; window.seen = 0;"
                      "clock.requestAnimationFrame(function count() { window.seen++; clock.requestAnimationFrame(count); }); } 1")
            time.sleep(3)
            scrolled.append(frame.run("window.seen"))
    finish(frame, ["NET_REPORT before connected=1", "NET_REPORT after connected=1"], 240, scroll)
    # Her password never was in the game's page.
    kept = frame.run("JSON.stringify(Object.entries(localStorage).filter(([k]) => !k.includes('/test/')))")
    assert PASSWORD not in kept and PASSWORD not in "\n".join(frame.log) and PASSWORD not in rig.log()
    assert scrolled[0] < 30, f"the browser still gave {scrolled[0]} frames in 3 s out of view, so this proved nothing"
    page.run("scrollTo(0, 0)")

    # Again, now with a login: it keeps nothing another game could take.
    rig.start(frame, "login remember\nnet report in\nend\n", extra=extra)
    window = page.window(rig.login)
    Browser.wait(lambda: window.run("!document.querySelector('#login button').disabled"), 20, "the game's code")
    # She forgot it: a code by email sets a new one, and the old one is no use.
    window.run("document.querySelector('#show-ask').click(); 1")
    if pictures:
        window.picture(pictures / "web-login-forgot.png")
    said = fill(window, "ask", name="Ember")
    assert "on its way" in said, said
    code = code_of(rig.mail.wait("Reset your Hellfeather password", 20))
    fresh = "ash and feathers"
    said = fill(window, "reset", code="ABCDEFGH", password=fresh, again=fresh)
    assert "wrong" in said, said
    if pictures:
        window.picture(pictures / "web-login-reset.png")
    said = fill(window, "reset", code=code, password=fresh, again=fresh)
    assert "log in" in said.lower(), said
    said = fill(window, "login", name="ember@example.com", password=PASSWORD)
    assert "Wrong user name" in said, said
    said = fill(window, "login", name="ember@example.com", password=fresh)
    assert "logged in" in said, said
    finish(frame, ["NET_REPORT in connected=1"], 90)
    names = json.loads(frame.run("JSON.stringify(Object.keys(localStorage))"))
    assert not any("login" in name for name in names), f"a login was kept: {names}"

    # Another game empties the storage they share.
    rig.start(frame, "net report idle\nend\n", extra=extra)
    finish(frame, ["NET_REPORT idle"], 60)
    frame.run("localStorage.clear(); 1")
    frame.go(frame.run("location.href"))
    Browser.wait(lambda: "closed (" in frame.run("document.querySelector('#status-text').textContent"), 90, "the restored script")
    assert any(name.endswith("/test/run.qshot") for name in json.loads(frame.run("JSON.stringify(Object.keys(localStorage))")))

    # A browser that blocks other sites' storage: the game starts and says so.
    frame.call("Page.addScriptToEvaluateOnNewDocument", source=
               "for (const name of ['localStorage', 'indexedDB']) Object.defineProperty(window, name, {get() { throw new DOMException('denied', 'SecurityError'); }});")
    frame.log.clear()
    frame.go(rig.url + "index.html")
    Browser.wait(lambda: frame.run("document.querySelector('#status').hidden"), 90, "the menu without storage")
    frame.run("Quaxel.save('/Saves/probe', new Uint8Array(3))")
    assert frame.run("!document.querySelector('#notice').hidden"), "nobody was told that saving is blocked"
    time.sleep(2)
    if pictures:
        page.picture(pictures / "web-itch-blocked.png")
    assert not [line for line in frame.log if "EXCEPTION" in line], frame.log[-10:]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--server", type=Path, default=SERVER_EXE)
    parser.add_argument("--shown", action="store_true")
    parser.add_argument("--pictures", type=Path)
    parser.add_argument("--logs", action="store_true", help="print what the page and server logged")
    parser.add_argument("--only", nargs="*", default=[])
    args = parser.parse_args()
    if not (SITE / "index.html").is_file():
        sys.exit("Package the web build first: ./build.ps1 -Platform web -Profile release")
    if args.pictures:
        args.pictures.mkdir(parents=True, exist_ok=True)

    def group(name, checks, origin=None):
        """One server and browser for checks that follow each other."""
        checks = [c for c in checks if not args.only or c.__name__.removeprefix("check_") in args.only]
        if not checks:
            return
        with tempfile.TemporaryDirectory(prefix="hf_web_", ignore_cleanup_errors=True) as folder:
            rig = page = None
            try:
                rig = Rig(Path(folder), args.server, origin, confirm=name == "itch")
                page = Browser(args.shown)
                for check in checks:
                    began = time.monotonic()
                    check(page, rig, args.pictures)
                    if args.logs:
                        print(f"--- {check.__name__} page", *page.log[-25:], "--- server", rig.log()[-1500:], sep="\n")
                    print(f"{check.__name__.removeprefix('check_')}: ok ({time.monotonic() - began:.0f} s)", flush=True)
            except Exception as error:
                if page and args.pictures:
                    page.picture(args.pictures / f"failed-{name}.png")
                print(f"===== {name}: {error}\n--- page", *(page.log[-60:] if page else []), "--- server", rig.log()[-3000:] if rig else "", sep="\n")
                failed.append(name)
            finally:
                if page:
                    page.close()
                if rig:
                    rig.close()

    def check_origin(page, rig, pictures):
        rig.start(page, WRONG)
        Browser.wait(lambda: "Failed to establish a connection" in "\n".join(page.log), 60, "a refusal")
        time.sleep(5)
        assert "joined: client" not in rig.log(), "a page from another site got in"

    failed, itch = [], ItchSite()
    jobs = [threading.Thread(target=group, args=job) for job in (
        ("play", [check_play, check_kept]), ("together", [check_together]), ("party", [check_party]), ("renew", [check_renew]), ("window", [check_window], itch.url.rstrip("/")), ("itch", [check_itch], itch.url.rstrip("/")), ("hidden", [check_hidden]),
        ("safety", [check_url, check_wrongkey, check_rightkey]), ("origin", [check_origin], "https://hellfeather.example"))]
    for job in jobs:
        job.start()
    for job in jobs:
        job.join()
    itch.close()
    if failed:
        sys.exit("WEB_FAILED " + " ".join(failed))
    print("WEB_OK")


if __name__ == "__main__":
    main()
