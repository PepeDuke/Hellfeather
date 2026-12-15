"""End-to-end .qrec v2 replay audit test (Multiplayer.md §13 & §19 Phase 10).

1. Runs Hellfeather.exe offline with --record-commands walk.qrec over a scripted walk.
2. Runs HellfeatherServer.exe --replay-audit walk.qrec and verifies exit 0 + REPLAY_AUDIT_OK.
3. Flips a byte inside tick 15's state hash in a copy (tampered.qrec), runs
   HellfeatherServer.exe --replay-audit tampered.qrec --records <dir> --character-id 4242,
   and verifies exit 1 + REPLAY_AUDIT_MISMATCH + persisted ledger plausibility flag + clean audit.
"""
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SERVER_EXE = ROOT / ".duck/build/server/debug/HellfeatherServer.exe"
CLIENT_EXE = ROOT / ".duck/build/windows/debug/Hellfeather.exe"


def main() -> None:
    if not SERVER_EXE.is_file():
        sys.exit(f"Missing {SERVER_EXE}; run duck build Hellfeather.Server.dkp first")
    if not CLIENT_EXE.is_file():
        sys.exit(f"Missing {CLIENT_EXE}; run duck build Hellfeather.Windows.dkp first")

    with tempfile.TemporaryDirectory(prefix="hellfeather_replay_audit_") as tmp:
        tmp_dir = Path(tmp)
        shot_file = tmp_dir / "walk.qshot"
        qrec_file = tmp_dir / "walk.qrec"
        tampered_file = tmp_dir / "tampered.qrec"
        records_dir = tmp_dir / "records"

        shot_file.write_text(
            "# Short deterministic walk for .qrec v2 replay audit\n"
            "hold d\n"
            "wait 0.8s\n"
            "release d\n"
            "hold w\n"
            "wait 0.6s\n"
            "release w\n"
            "wait 0.2s\n",
            encoding="utf-8",
        )

        # 1. Record .qrec v2 commands + per-tick state hashes from real Hellfeather client.
        rec = subprocess.run(
            [
                str(CLIENT_EXE),
                "--hidden",
                "--no-menu",
                "--seed", "7",
                "--shot-file", str(shot_file),
                "--record-commands", str(qrec_file),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert rec.returncode == 0, f"Client recording failed ({rec.returncode}):\n{rec.stdout}\n{rec.stderr}"
        assert qrec_file.is_file() and qrec_file.stat().st_size > 32 + 24 * 30, f"Expected populated .qrec v2 file: {qrec_file}"

        # 2. Honest replay audit must pass with exit code 0.
        ok_run = subprocess.run(
            [
                str(SERVER_EXE),
                "--replay-audit", str(qrec_file),
                "--seed", "7",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert ok_run.returncode == 0 and "REPLAY_AUDIT_OK" in ok_run.stdout, (
            f"Honest replay audit failed ({ok_run.returncode}):\n{ok_run.stdout}\n{ok_run.stderr}"
        )

        # 3. Flip 1 byte in record #15's state hash (header=32 B, each record=24 B, hash at +16..+23).
        raw = bytearray(qrec_file.read_bytes())
        target_offset = 32 + 14 * 24 + 16
        raw[target_offset] ^= 0x5A
        tampered_file.write_bytes(raw)

        bad_run = subprocess.run(
            [
                str(SERVER_EXE),
                "--replay-audit", str(tampered_file),
                "--seed", "7",
                "--records", str(records_dir),
                "--character-id", "4242",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert bad_run.returncode == 1 and "REPLAY_AUDIT_MISMATCH" in bad_run.stdout, (
            f"Tampered replay audit should have failed with mismatch ({bad_run.returncode}):\n{bad_run.stdout}\n{bad_run.stderr}"
        )

        # 4. Verify the ReplayAuditMismatch plausibility flag (reason=5) persisted into ledger.db.
        db_path = records_dir / "ledger.db"
        assert db_path.is_file(), f"Expected ledger.db at {db_path}"
        con = sqlite3.connect(str(db_path))
        try:
            rows = con.execute("SELECT character_id, reason_code FROM ledger_plausibility_flags WHERE character_id = 4242").fetchall()
        finally:
            con.close()
        assert len(rows) == 1 and rows[0][1] == 5, f"Expected ReplayAuditMismatch flag (reason=5), got {rows}"

        ok_line = [l for l in ok_run.stdout.splitlines() if "REPLAY_AUDIT_OK" in l][-1]
        bad_line = [l for l in bad_run.stdout.splitlines() if "REPLAY_AUDIT_MISMATCH" in l][-1]
        print("End-to-end .qrec v2 Replay Audit test PASSED!")
        print(f"  Honest:   {ok_line}")
        print(f"  Tampered: {bad_line}")
        print(f"  Ledger:   persisted plausibility_flag (character_id=4242, reason_code=5)")


if __name__ == "__main__":
    main()
