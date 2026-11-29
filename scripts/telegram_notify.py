"""Send a Telegram alert when a configured ticker crosses its percentage threshold."""
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def matching_rows(config, snapshot):
    alert = config.get("priceChecker", {}).get("telegramAlert", {})
    if not alert.get("enabled"):
        return []
    wanted = str(alert.get("ticker", "")).strip().upper()
    threshold = alert.get("thresholdPct", 0)
    if not _finite(threshold) or threshold <= 0:
        return []
    return [
        row for row in snapshot.get("instruments", [])
        if (not wanted or str(row.get("ticker", "")).upper() == wanted)
        and _finite(row.get("current_pct_change"))
        and abs(row["current_pct_change"]) >= threshold
    ]


def send_message(text):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        raise RuntimeError("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID repository secrets are required.")
    body = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    request = urllib.request.Request(
        "https://api.telegram.org/bot" + token + "/sendMessage",
        data=body, method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not payload.get("ok"):
        raise RuntimeError("Telegram API rejected the message.")


def format_alert(row, threshold):
    session = {"PRE_MARKET": "Pre-market", "POST_MARKET": "Post-market"}.get(
        row.get("price_session"), "Regular"
    )
    return (
        "STKREF price alert\n"
        f"{row.get('ticker', '')} · {session}\n"
        f"Price: {row.get('current_price')}\n"
        f"Change: {row.get('current_pct_change'):.2f}%\n"
        f"Threshold: {threshold:.2f}%"
    )


def main():
    config = json.loads((ROOT / "data/stock-tickers.json").read_text(encoding="utf-8"))
    snapshot = json.loads((ROOT / "market-data.json").read_text(encoding="utf-8"))
    alert = config.get("priceChecker", {}).get("telegramAlert", {})
    rows = matching_rows(config, snapshot)
    if not alert.get("enabled") or not rows:
        print("Telegram alert not sent: flag is No or threshold not met.")
        return 0
    # The mobile number is an admin contact field. Telegram delivery uses the
    # private chat ID secret required by the Telegram Bot API.
    if not str(alert.get("mobileNumber", "")).strip() and not os.environ.get("TELEGRAM_CHAT_ID", "").strip():
        raise RuntimeError("Telegram alert mobile number or TELEGRAM_CHAT_ID is not configured.")
    threshold = float(alert["thresholdPct"])
    for row in rows:
        send_message(format_alert(row, threshold))
        print("Telegram alert sent for", row.get("ticker"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
