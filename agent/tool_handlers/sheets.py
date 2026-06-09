import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

SHEET_HEADERS = [
    "Region", "Name", "Address", "Email", "Phone",
    "Website", "Facebook", "Instagram", "TikTok", "Last Updated",
]

REGION_LABELS = {
    "georgia_usa": "Georgia, USA",
    "ottawa_canada": "Ottawa, Canada",
}


def _get_client(client_id: str, client_secret: str, token_path: str):
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    import gspread

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive.file",
    ]

    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, scopes)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            client_config = {
                "installed": {
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "redirect_uris": ["http://localhost"],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            }
            flow = InstalledAppFlow.from_client_config(client_config, scopes)
            auth_url, _ = flow.authorization_url(prompt="consent")

            print("\n" + "=" * 60)
            print("GOOGLE AUTHORIZATION REQUIRED")
            print("=" * 60)
            print("\nOpen this URL in your browser:\n")
            print(auth_url)
            print("\nAfter you approve access, your browser will redirect to")
            print("a localhost URL that won't load — that's expected.")
            print("Copy the full URL from your browser's address bar and")
            print("paste it below.\n")

            redirect_response = input("Paste the redirect URL here: ").strip()
            flow.fetch_token(authorization_response=redirect_response)
            creds = flow.credentials

        os.makedirs(os.path.dirname(token_path) or ".", exist_ok=True)
        with open(token_path, "w") as f:
            f.write(creds.to_json())
        logger.info("Saved Google auth token to %s", token_path)

    return gspread.authorize(creds)


def write_to_sheet(
    sheet_id: str,
    client_id: str,
    client_secret: str,
    token_path: str,
    bookstores: list,
) -> dict[str, Any]:
    from agent.tool_handlers.state import reset_write_counter

    try:
        client = _get_client(client_id, client_secret, token_path)
        sheet = client.open_by_key(sheet_id)

        try:
            ws = sheet.worksheet("Bookstores")
        except Exception:
            ws = sheet.add_worksheet(title="Bookstores", rows=2000, cols=10)

        existing = ws.get_all_values()
        if not existing or existing[0] != SHEET_HEADERS:
            ws.clear()
            ws.append_row(SHEET_HEADERS, value_input_option="RAW")

        existing_names = set()
        for row in existing[1:]:
            if len(row) >= 2:
                existing_names.add(row[1].strip().lower())

        new_rows = []
        for b in bookstores:
            if b.name.strip().lower() not in existing_names:
                label = REGION_LABELS.get(b.region, b.region)
                new_rows.append(b.to_sheet_row(label))

        if new_rows:
            ws.append_rows(new_rows, value_input_option="RAW")

        reset_write_counter()
        logger.info("Wrote %d new rows to Google Sheet", len(new_rows))

        return {
            "status": "success",
            "rows_written": len(new_rows),
            "total_in_sheet": len(existing) - 1 + len(new_rows),
        }

    except Exception as exc:
        logger.error("write_to_sheet failed: %s", exc)
        return {"status": "error", "message": str(exc)}
