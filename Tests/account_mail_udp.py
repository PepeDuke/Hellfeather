"""Emailed codes, live over local UDP with a pretend mail server: a hidden
client registers, confirms its email and plays, sets a new password with "Forgot password?", then
deletes the account from Options. Nothing of it may be left on the server.

    python Tests/account_mail_udp.py [--client FILE] [--server FILE]
"""
import argparse
import re
import socket
import sqlite3
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from hub_visibility_udp import wait_for_port
from multiplayer_udp import CLIENT_EXE, SERVER_EXE, ROOT

OLD, NEW = "feathers and ash", "ash and feathers"
START = "resolution 1280x720\n"
# Clicks are at 1280x720, where the UI is drawn at twice its size.
PLAY = START + """login register
type file "{code}"
type enter
wait until loggedin max 20s
enter Ember
wait until playing max 60s
leave
net report made
end
"""
RESET = START + """wait 3s
click on screen 754 385
wait 0.3s
type Ember
type enter
type file "{wrong}"
type tab
type "{new}"
type tab
type "{new}"
type enter
wait 1s
type file "{code}"
type tab
type "{new}"
type tab
type "{new}"
type enter
wait 1.5s
type "{new}"
type enter
wait until loggedin max 20s
net report reset
end
"""
DELETE = START + """login
wait until loggedin max 20s
wait 2s
click on screen 198 640
wait 0.5s
click on screen 640 {delete_y}
wait 0.5s
click on screen 520 {button_y}
type file "{code}"
wait 0.3s
click on screen 520 {button_y}
wait 3s
end
"""


class MailServer:
    """Takes mail like Postfix does, and keeps it."""

    def __init__(self):
        self.mails = []
        self.socket = socket.create_server(("127.0.0.1", 0))
        self.port = self.socket.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while True:
            try:
                link, _ = self.socket.accept()
            except OSError:
                return
            # The game server may be gone already, also while closing.
            try:
                with link, link.makefile("rwb") as talk:
                    self.hear(talk)
            except OSError:
                pass

    def hear(self, talk):
        def say(text):
            talk.write(text.encode() + b"\r\n")
            talk.flush()

        say("220 here")
        body = None
        for line in talk:
            if body is not None:
                if line == b".\r\n":
                    self.mails.append(body.decode("ascii"))
                    body = None
                    say("250 taken")
                else:
                    body += line
            elif line.upper().startswith(b"DATA"):
                body = b""
                say("354 go")
            elif line.upper().startswith(b"QUIT"):
                return
            else:
                say("250 ok")

    def wait(self, subject, seconds=15):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            for mail in self.mails:
                if f"Subject: {subject}" in mail:
                    return mail
            time.sleep(0.1)
        raise TimeoutError(f"no mail '{subject}', only {self.mails}")


def code_of(mail):
    assert "To: <ember@example.com>" in mail, mail
    return re.search(r"^    ([A-Z2-9]{8})\r?$", mail, re.M).group(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--server", type=Path, default=SERVER_EXE)
    parser.add_argument("--client", type=Path, default=CLIENT_EXE)
    args = parser.parse_args()
    mail = MailServer()
    with tempfile.TemporaryDirectory(prefix="hf_mail_", ignore_cleanup_errors=True) as folder:
        tmp = Path(folder)
        made = subprocess.run([args.server, "--make-secrets", tmp / "secrets"], cwd=ROOT, text=True,
                              capture_output=True, timeout=30, check=True)
        key = re.search(r"SERVER_PUBLIC_KEY=(\S+)", made.stdout).group(1)
        with (tmp / "server").open("w") as log:
            server = subprocess.Popen([args.server, "--bind", "127.0.0.1", "--port", "0", "--seed", "7",
                                       "--port-file", tmp / "port", "--records", tmp / "records",
                                       "--accounts", tmp / "accounts", "--registrations-per-day", "2",
                                       "--secrets", tmp / "secrets", "--mail-port", str(mail.port),
                                       "--mail-from", "noreply@hellfeather.net", "--confirm-email"],
                                      cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)

        def play(label, script, password, meanwhile=None):
            (tmp / "user").write_text(f"TEST_EMAIL=ember@example.com\nTEST_USER=Ember\nTEST_PASSWORD={password}\n")
            (tmp / f"{label}.qshot").write_text(script)
            with (tmp / label).open("w") as out:
                client = subprocess.Popen([args.client, "--connect", "127.0.0.1", "--port", port, "--server-key", key,
                                           "--live", "--shot-file", tmp / f"{label}.qshot", "--hidden", "--test-user", tmp / "user"],
                                          cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
            try:
                if meanwhile:
                    meanwhile()
                exit_code = client.wait(timeout=100)
            finally:
                if client.poll() is None:
                    client.kill()
                    client.wait(timeout=15)
            said = (tmp / label).read_text(errors="replace")
            # Losing the account restarts the game to its start screen, and the script with it.
            restarted = label == "delete" and "Shot stopped before its end" in said
            assert exit_code == 0 or restarted, f"the {label} client failed ({exit_code})\n{said[-2500:]}"
            return said

        def hand_over(name, subject):
            code = code_of(mail.wait(subject))
            whole = tmp / f"{name}.new"
            whole.write_text(code)
            whole.rename(tmp / name)
            return code

        def stored():
            """Every byte the server keeps, but its log and secrets."""
            files = [f for part in ("records", "accounts") for f in (tmp / part).rglob("*") if f.is_file()]
            return b"".join(f.read_bytes() for f in files).lower()

        try:
            port = str(wait_for_port(tmp / "port", 90))

            def confirm():
                mail.wait("Confirm your email for Hellfeather")
                time.sleep(1)
                assert b"ember" not in stored(), "an unconfirmed account was saved"
                hand_over("confirm-code", "Confirm your email for Hellfeather")

            play("made", PLAY.format(code=(tmp / "confirm-code").as_posix()), OLD, confirm)
            assert b"ember@example.com" in stored()

            def reset():
                mail.wait("Reset your Hellfeather password")
                time.sleep(1)
                (tmp / "wrong").write_text("ABCDEFGH")
                time.sleep(1)
                hand_over("reset-code", "Reset your Hellfeather password")

            play("reset", RESET.format(new=NEW, wrong=(tmp / "wrong").as_posix(), code=(tmp / "reset-code").as_posix()), NEW, reset)
            mail.wait("Your Hellfeather password was changed", 5)
            # From the panels' own layout, in grid pixels, times two.
            tall = 26 + 6 * 23 + 16
            delete_y = 2 * ((360 - tall) // 2 + tall - 10)
            script = DELETE.format(delete_y=delete_y, button_y=2 * (232 - 24 + 8), code=(tmp / "delete-code").as_posix())
            play("delete", script, NEW, lambda: hand_over("delete-code", "Confirm deleting your Hellfeather account"))
            mail.wait("Your Hellfeather account was deleted", 5)
            text = (tmp / "server").read_text(errors="replace")
            for expected in (r"register \(ConfirmEmail\)", r"email confirmed, ok: Ember", r"password reset refused \(WrongCode\)", r"password reset \(PasswordChanged\)", r"delete account 1: AccountDeleted"):
                assert re.search(expected, text), f"not in the server's log: {expected}"
            for secret in (OLD, NEW, "ember@example.com", (tmp / "confirm-code").read_text(), (tmp / "reset-code").read_text(), (tmp / "delete-code").read_text()):
                assert secret not in text, "the server's log holds something private"
        except Exception:
            print((tmp / "server").read_text(errors="replace")[-3000:])
            raise
        finally:
            server.kill()
            server.wait(timeout=15)
        # What a query finds; SQLite may keep freed bytes, MariaDB runs live.
        with sqlite3.connect(tmp / "records/ledger.db") as db:
            for (table,) in db.execute("select name from sqlite_master where type='table'").fetchall():
                rows = str(db.execute(f"select * from [{table}]").fetchall()).lower()
                assert "ember" not in rows, f"{table} still knows her: {rows[:300]}"
                if table in ("accounts", "account_sessions", "ledger_character_records", "ledger_quest_progress"):
                    assert rows == "[]", f"{table}: {rows[:300]}"
    print(f"ACCOUNT_MAIL_OK mails={len(mail.mails)}")


if __name__ == "__main__":
    main()
