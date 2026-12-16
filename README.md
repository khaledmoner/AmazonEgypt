# Amazon Egypt Telegram forwarder — isolated channel

Sources: `@beboexperience1`, `@epichardware`, `@Sal7lyEgypt`, `@deals_me`.

All posts target **one** channel (`TELEGRAM_DESTINATION`), initially **@EgyptDeaIs** (trial channel) and use published affiliate tag **khaled0a2-21**. No round-robin, secondary destinations or old Noon footer.

## Deploy on Railway

1. Create a new private GitHub repository and upload these files. Do not upload `.env`, Telegram session files or `data/`.
2. Create a **new Railway service**, connect this repository. Use Dockerfile builder.
3. In Railway Variables, set all values from `.env.example` and set `TELEGRAM_DESTINATION=@EgyptDeaIs` for the trial, or use the channel numeric ID (`-100...`). Change only that Railway variable when moving to the production channel; redeploy/restart the service to apply it.
4. Set `AMAZON_API_PARTNER_TAG` to the partner tag issued for this new Amazon API account. Published affiliate URLs use `khaled0a2-21` as requested.
5. Create a Telegram bot through @BotFather, add it to the destination channel as administrator with **Post Messages** permission, and set its secret token in `TELEGRAM_BOT_TOKEN` on Railway. **All outgoing messages/photos are sent by this bot, not by a Telegram user account.**
6. `TELEGRAM_SESSION` is a Telethon **user StringSession used ONLY to read source channels**. A bot token alone cannot read posts from arbitrary public channels unless it is an authorized participant with appropriate access. The read-only session account must have access to all four sources; it does NOT need to be admin on the destination. `TELEGRAM_API_ID`/`TELEGRAM_API_HASH` are still required for the source reader. A numeric channel ID goes in `TELEGRAM_DESTINATION`, not `TELEGRAM_API_ID`.
7. Run exactly one replica/worker per Telegram session. If persistent state across deploys is needed, mount a Railway volume and set `STATE_DIR` to its path.

**Safety:** Startup fails if `TELEGRAM_DESTINATION` or `AMAZON_API_PARTNER_TAG` are missing. Do not reuse the old service's state volume or Telegram session without considering account/session conflicts. The code has only been syntax-checked here, not live-tested with Telegram or Amazon.

**Trial safety:** The destination is read exclusively from the required Railway `TELEGRAM_DESTINATION` variable; it is intentionally not hardcoded in Python. Exactly one destination is used, with no round-robin. The bot must have Post Messages permission in @EgyptDeaIs; the user session reads sources only.

**Important:** The Bot API publisher is independent from the source reader. Never expose `TELEGRAM_BOT_TOKEN` or `TELEGRAM_SESSION` in GitHub. Tested for Python syntax and static send-path routing only; end-to-end Telegram/Amazon delivery needs a live Railway trial.

## Resale and duplicate rules

- **No resale products**: New listings only; the source does not append Amazon Resale / used / renewed prices or links. API responses with only resale/used listings are skipped.
- **Deduplication**: `PRODUCT_DEDUP_DAYS=30` by default. ASIN keys are shared across all four source channels, so the same product from another source is skipped within that window; multi-item posts check each item independently. Promotions also use the retention window.
- **Persistent state is essential**: mount a Railway volume at `/data` and set `STATE_DIR=/data` in the service. The record is stored in `forwarder_eg_sent_today.json`; without a volume, redeploys can erase the history. Keep a single Railway replica.
- **Changes take effect on new posts only**: previous Telegram posts aren't edited or removed. The default `AMAZON_PAGE_FALLBACK=0` is kept.

## Short links from deals_me (3rrood.com)

If the direct HTTP expansion cannot verify an Amazon EG destination, the code tries a bounded browser/JavaScript redirect check. Upload `shortlink_browser_resolver.py` alongside the main `.py` file. Only a verified `amazon.eg` URL is accepted; the affiliate tag is then rewritten to `khaled0a2-21`. If a redirect is blocked or requires manual action, the post is skipped with a diagnostic log rather than published with the original link. Set `SHORTLINK_BROWSER_FALLBACK=0` to disable this fallback on Railway. This feature was syntax checked but cannot be guaranteed for sites using CAPTCHAs or other protections.


## Strict fresh-start / no old posts

- Every deployment/restart takes each source channel's latest message ID BEFORE registering the listener. Messages already present at startup are never posted, even when the Railway volume holds an older cursor.
- NewMessage processes posts created after startup; the polling safety-net (60 seconds) catches messages missed by live updates.
- `SOURCE_INITIAL_BACKFILL_HOURS` and `SOURCE_INITIAL_BACKFILL_LIMIT` are intentionally ignored: history recovery is disabled.
- Logs include `[FRESH START]` and `[POLL]` with each source's baseline.
- `STATE_DIR=/data` and a mounted Railway volume remain recommended for product dedup, but old source messages are not replayed on restart.
- Arabic Amazon product screenshots remain real page captures (not mockups); the target crop is adjusted to approximately 1.76:1, closer to the supplied reference, while retaining the current 15% text enlargement, price/seller frames, real product images and caption logic.

## sal7.ly and 3rrood.com

Retains the existing HTTP/curl/browser short-link resolution, seller/price checks, Bot API single-destination publishing, and `khaled0a2-21` tag.

### Telegram post format (December 16 update)
- When a verified price discount exists: **خصم ممتاز X% على [عنوان المنتج]** 🔥; next line `بسعر Xج بدلاً من Yج✅` with old price struck through; then bold affiliate link.
- Without a discount: **عرض على [عنوان المنتج]**; next line `بسعر Xج ✅`; then bold affiliate link.
- This is HTML sent to Telegram; no random promotional opening lines. Multi-product posts use one screenshot of the first product and written sections for every eligible product.
