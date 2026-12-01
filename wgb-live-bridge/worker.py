import hashlib
import logging
import os
import uuid

import httpx
from TikTokLive import TikTokLiveClient
from TikTokLive.events import ConnectEvent, DisconnectEvent, GiftEvent

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("ronaldo-messi-live-bridge")

HANDLE = os.environ.get("TIKTOK_USERNAME", "ilqar0087").lstrip("@")
INGEST_URL = os.environ["WGB_INGEST_URL"].rstrip("/")
INGEST_SECRET = os.environ["WGB_INGEST_SECRET"]

if not INGEST_URL.startswith("https://"):
    raise RuntimeError("WGB_INGEST_URL must be an HTTPS endpoint")

client = TikTokLiveClient(unique_id=HANDLE)
http = httpx.Client(timeout=15.0)


def player_for_gift(name: str):
    key = " ".join(str(name or "").casefold().split())
    if key in {"rose", "roses", "gül", "gul"} or "rose" in key or "gül" in key or "gul" in key:
        return "ronaldo"
    if key in {"football", "soccer", "futbol", "top", "futbol topu"} or "football" in key or "soccer" in key or "futbol" in key:
        return "messi"
    return None


async def send_gift(event: GiftEvent) -> None:
    gift = event.gift
    gift_name = str(getattr(gift, "name", "") or "Unknown gift")
    player = player_for_gift(gift_name)
    if not player:
        log.info("Unmapped gift ignored: %s", gift_name)
        return

    repeat_end = bool(getattr(gift, "repeat_end", True))
    gift_type = getattr(gift, "gift_type", None)
    repeat_count = max(1, int(getattr(gift, "repeat_count", 1) or 1))
    if gift_type == 1 and not repeat_end:
        return

    source_id = getattr(event, "msg_id", None) or uuid.uuid4().hex
    event_id = hashlib.sha256(str(source_id).encode("utf-8")).hexdigest()
    payload = {
        "giftName": gift_name,
        "eventId": event_id,
        "repeatCount": min(repeat_count, 10000),
        "repeatEnd": repeat_end,
    }
    response = http.post(
        INGEST_URL,
        json=payload,
        headers={"Authorization": f"Bearer {INGEST_SECRET}"},
    )
    response.raise_for_status()
    log.info("Forwarded %s x%d from @%s to %s",
             gift_name, repeat_count, HANDLE, player)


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


if __name__ == "__main__":
    log.info("Starting Ronaldo–Messi TikTok LIVE bridge for @%s", HANDLE)
    try:
        client.run()
    finally:
        http.close()
