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


## Telegram source polling safety net

Push updates are supplemented by per-source polling every 60 seconds. Each source has a checkpoint in `STATE_DIR/source_poll_cursors.json`, so Railway volume must be mounted at `/data` and `STATE_DIR=/data` set. On the first startup of this version only, recover up to 15 posts per source from the preceding 12 hours, processed in chronological order. `NewMessage` and polling are serialized and ASIN dedup remains active. The recovery window and limits can be changed through `SOURCE_INITIAL_BACKFILL_HOURS`, `SOURCE_INITIAL_BACKFILL_LIMIT`, `SOURCE_POLL_INTERVAL_SECONDS`, `SOURCE_POLL_LIMIT`. Keep only one Railway instance per Telegram Session. Logs: `[POLL]`, `[POLL/EVENT]`, `[INCOMING]`.

## sal7.ly short links (curl fallback)

`sal7.ly` is resolved with the existing HTTP redirect parser first. If that does not reach `amazon.eg`, a bounded `curl -L` GET follows the link as the user's successful curl test did. Only an `amazon.eg` final URL is accepted, and the published link is rebuilt from the ASIN with `khaled0a2-21`. Dockerfile installs curl and copies `shortlink_browser_resolver.py` as well. Unresolvable URLs remain skipped, with an explicit log. No source/channel/publishing rule changes.
