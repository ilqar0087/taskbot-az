# WORLD GIFT BATTLE — TikTok LIVE bridge

This is an isolated Render Background Worker for forwarding mapped public TikTok LIVE gifts to the existing Floot app. It does not modify the TaskBot AZ bot entry point.

## Render settings

- Root Directory: `wgb-live-bridge`
- Runtime: Python
- Build Command: `pip install -r requirements.txt`
- Start Command: `python worker.py`

Set these Environment Variables in Render (never commit them):

- `TIKTOK_USERNAME` = `@ilqar0087`
- `WGB_INGEST_URL` = `https://1d4ac7b9-2b92-433c-8f38-d76b31ccea68.sandbox.floot.app/_api/gifts` (preview endpoint; for permanent live use, use the published app's API domain)
- `WGB_INGEST_SECRET` = the existing Floot secret `WGB_INGEST_SECRET_V2`
- Optional `GIFT_MAP_JSON` = JSON object mapping exact TikTok gift names to club IDs. Club IDs: Sabah `sab`, Qarabağ `qar`, Neftçi `nef`, Turan Tovuz `tur`, Kəpəz `kep`.

Default gift aliases: Rose → Sabah, Football → Qarabağ, Heart → Turan Tovuz, Ice Cream → Kəpəz, TikTok/Coin → Neftçi. Check actual gift names in the worker logs and configure exact aliases if TikTok returns different labels.

## Important

TikTokLive is an unofficial, reverse-engineered client and can stop working when TikTok changes its service. It can only read a public LIVE while the account is live. This worker is not live until deployed and all three required environment variables are configured. Do not put secrets in GitHub or chat.
