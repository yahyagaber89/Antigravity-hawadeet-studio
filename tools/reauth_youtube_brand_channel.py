"""Re-authenticate config/youtube_token.json strictly to the @7awadeetbusiness Brand Account."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from google_auth_oauthlib.flow import InstalledAppFlow  # type: ignore
from googleapiclient.discovery import build  # type: ignore

from core.youtube_client import YouTubeClient

EXPECTED_HANDLE = "@7awadeetbusiness"
CLIENT_SECRET = ROOT_DIR / "config" / "client_secret.json"
TOKEN_FILE = ROOT_DIR / "config" / "youtube_token.json"
BACKUP_FILE = ROOT_DIR / "config" / "youtube_token_7awadeetstudio_backup.json"


def main() -> int:
    if not CLIENT_SECRET.exists():
        print(f"ERROR: Missing {CLIENT_SECRET}", flush=True)
        return 1

    if TOKEN_FILE.exists() and not BACKUP_FILE.exists():
        shutil.copy2(TOKEN_FILE, BACKUP_FILE)
        print(f"Backed up previous token -> {BACKUP_FILE.name}", flush=True)

    print("Launching Google OAuth browser flow — on the SECOND screen select Brand Account '@7awadeetbusiness'...", flush=True)
    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), YouTubeClient.SCOPES)
    creds = flow.run_local_server(port=0, prompt="select_account")

    svc = build("youtube", "v3", credentials=creds)
    resp = svc.channels().list(part="id,snippet,status", mine=True).execute()
    items = resp.get("items") or []
    if not items:
        print("ERROR: Authenticated Google account returned 0 YouTube channels; youtube_token.json NOT overwritten.", flush=True)
        return 2

    ch = items[0]
    snip = ch.get("snippet") or {}
    st = ch.get("status") or {}
    handle = str(snip.get("customUrl") or "").strip()
    title = str(snip.get("title") or "").strip()
    cid = str(ch.get("id") or "").strip()
    long_ok = st.get("longUploadsStatus")

    print(
        f"Authenticated Channel -> id={cid} | title={title!r} | customUrl={handle!r} | longUploads={long_ok}",
        flush=True,
    )
    if handle.lower() != EXPECTED_HANDLE.lower():
        print(
            f"ERROR: Selected channel {handle!r} does NOT match required {EXPECTED_HANDLE!r}. "
            "Did NOT overwrite config/youtube_token.json!",
            flush=True,
        )
        return 3

    TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    print(f"SUCCESS: Saved @7awadeetbusiness OAuth token -> {TOKEN_FILE}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
