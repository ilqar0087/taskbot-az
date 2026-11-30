# WORLD GIFT BATTLE — TikTok LIVE bridge (Fly.io)

This folder contains the separate background worker. It does not change the main TaskBot AZ app.

## Fly.io deployment

Fly.io deploys from a local source directory with `flyctl`; this is not a Render-style dashboard build form.

1. Install and sign in to `flyctl`.
2. Create the Fly app once (if it does not already exist):
   ```sh
   fly apps create wgb-live-bridge-ilqar0087
   ```
   If that name is unavailable, choose another unique app name and update `app` in `fly.toml`.
3. Set the runtime secrets. Use the **published, permanent** Floot API endpoint, not the temporary preview URL:
   ```sh
   fly secrets set TIKTOK_USERNAME=@ilqar0087 WGB_INGEST_URL=https://YOUR-PUBLISHED-FLOOT-DOMAIN/_api/gifts WGB_INGEST_SECRET='YOUR_EXISTING_WGB_INGEST_SECRET_V2_VALUE'
   ```
   Do not commit secrets to GitHub or paste them into chat. The value for `WGB_INGEST_SECRET` must be the existing Floot secret `WGB_INGEST_SECRET_V2`.
4. From the repository root, deploy only this worker directory:
   ```sh
   fly deploy ./wgb-live-bridge
   ```

The app is a continuously running worker and needs a running Fly Machine. Check Fly.io's current pricing before deploying; do not add a payment method or enable paid billing unless you approve it.

## Gift mapping

Defaults:
- Rose → Sabah FK (`sab`)
- Football → Qarabağ FK (`qar`)
- Heart → Turan Tovuz FK (`tur`)
- Ice Cream → Kəpəz FK (`kep`)
- TikTok / Coin → Neftçi FK (`nef`)

Optional overrides can be supplied as the `GIFT_MAP_JSON` Fly secret, for example:
```sh
fly secrets set GIFT_MAP_JSON='{"rose":"sab","football":"qar"}'
```

## Important

- TikTokLive is an unofficial, reverse-engineered integration and may break when TikTok changes its service.
- A public LIVE must be active for connection testing.
- This worker has not yet been verified against a real LIVE session.
- The Floot app must be published before using a permanent production endpoint. A temporary preview URL is not suitable for a permanent worker.
- Never share TikTok passwords, session cookies, or the Floot ingest secret in chat.
