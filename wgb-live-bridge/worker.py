import asyncio
import hashlib
import json
import logging
import os
import re
import time
from typing import Optional

import httpx
from TikTokLive import TikTokLiveClient
from TikTokLive.events import ConnectEvent, DisconnectEvent, GiftEvent

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("wgb-live-bridge")

HANDLE = os.environ["TIKTOK_USERNAME"].lstrip("@")
INGEST_URL = os.environ["WGB_INGEST_URL"].rstrip("/")
INGEST_SECRET = os.environ["WGB_INGEST_SECRET"]

# Override names with a JSON object, e.g.
# {"Rose":"sab","Football":"qar","Heart":"tur","Ice Cream":"kep","TikTok":"nef"}
DEFAULT_GIFT_MAP = {
    "rose": "sab",
    "football": "qar",
    "heart": "tur",
    "ice cream": "kep",
    "icecream": "kep",
    "tiktok": "nef",
    "coin": "nef",
}
try:
    GIFT_MAP = {str(k).strip().casefold(): str(v).strip()
                for k, v in json.loads(os.getenv("GIFT_MAP_JSON", "{}")).items()}
    GIFT_MAP = {**DEFAULT_GIFT_MAP, **GIFT_MAP}
except Exception as exc:
    raise RuntimeError("GIFT_MAP_JSON must be a valid JSON object") from exc

ALLOWED_CLUBS = {"sab", "qar", "nef", "tur", "kep"}
if not INGEST_URL.startswith("https://"):
    raise RuntimeError("WGB_INGEST_URL must be an HTTPS endpoint")

client = TikTokLiveClient(unique_id=HANDLE)
http: Optional[httpx.AsyncClient] = None


def clean_name(value: object) -> str:
    return re.sub(r"\\s+", " ", str(value or "")).strip().casefold()


def club_for_gift(name: str) -> Optional[str]:
    key = clean_name(name)
    if key in GIFT_MAP:
        return GIFT_MAP[key]
    for alias, club in GIFT_MAP.items():
        if alias and alias in key:
            return club
    return None


async def send_gift(event: GiftEvent) -> None:
    gift = event.gift
    gift_name = str(getattr(gift, "name", "") or "Unknown gift")
    club_id = club_for_gift(gift_name)
    if club_id not in ALLOWED_CLUBS:
        log.info("Unmapped gift ignored: %s", gift_name)
        return

    # TikTok sends streak updates repeatedly; only send the completed streak.
    repeat_end = bool(getattr(gift, "repeat_end", True))
    gift_type = getattr(gift, "gift_type", None)
    repeat_count = max(1, int(getattr(gift, "repeat_count", 1) or 1))
    if gift_type == 1 and not repeat_end:
        return

    user = getattr(event, "user", None)
    sender = str(getattr(user, "unique_id", None) or getattr(user, "nickname", None) or "TikTok viewer")
    # Event fields differ by library/TikTok version. Hash a stable event description
    # so retries do not inflate the score; the backend also enforces unique eventId.
    raw_id = "|".join([
        sender,
        str(getattr(gift, "id", "")),
        str(getattr(event, "timestamp", "")),
        str(getattr(event, "repeat_count", repeat_count)),
        str(gift_name),
    ])
    event_id = hashlib.sha256(raw_id.encode("utf-8")).hexdigest()

    payload = {
        "type": "gift",
        "eventId": event_id,
        "countryId": club_id,
        "giftName": gift_name,
        "senderName": sender,
        "quantity": min(repeat_count, 10000),
    }
    assert http is not None
    response = await http.post(
        INGEST_URL,
        json=payload,
        headers={"x-wgb-secret": INGEST_SECRET},
        timeout=15.0,
    )
    response.raise_for_status()
    log.info("Forwarded %s x%d from @%s to %s", gift_name, repeat_count, sender, club_id)


@client.on(ConnectEvent)
async def on_connect(_: ConnectEvent) -> None:
    log.info("Connected to public TikTok LIVE: @%s", HANDLE)


@client.on(DisconnectEvent)
async def on_disconnect(_: DisconnectEvent) -> None:
    log.warning("TikTok LIVE disconnected")


@client.on(GiftEvent)
async def on_gift(event: GiftEvent) -> None:
    try:
        await send_gift(event)
    except Exception:
        log.exception("Could not forward TikTok gift")


async def main() -> None:
    global http
    http = httpx.AsyncClient()
    try:
        log.info("Starting WORLD GIFT BATTLE bridge for @%s", HANDLE)
        client.run()
    finally:
        await http.aclose()


if __name__ == "__main__":
    main()
