import logging
from typing import Any
from pathlib import Path

logger = logging.getLogger(__name__)

SHEET_HEADERS = [
    "Region", "Name", "Address", "Email", "Phone",
    "Website", "Facebook", "Instagram", "TikTok", "Last Updated",
]

REGION_LABELS = {
    "georgia_usa": "Georgia, USA",
    "ottawa_canada": "Ottawa, Canada",
}


def _get_client(credentials_path: str):
    from google.oauth2.service_account import Credentials
    import gspread

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive.file",
    ]
    creds = Credentials.from_service_account_file(credentials_path, scopes=scopes)
    return gspread.authorize(creds)


def write_to_sheet(
    sheet_id: str,
    credentials_path: str,
    bookstores: list,
) -> dict[str, Any]:
    from agent.tool_handlers.state import reset_write_counter

    if not Path(credentials_path).exists():
        return {
            "status": "error",
            "message": f"Credentials file not found: {credentials_path}",
        }

    try:
        client = _get_client(credentials_path)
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
