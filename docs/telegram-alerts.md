# Telegram price alerts

The saved settings are under `priceChecker.telegramAlert`:

- `enabled`: the admin Yes/No flag.
- `mobileNumber`: the configured mobile/contact number.
- `ticker`: one ticker, or blank for all enabled tickers.
- `thresholdPct`: a positive percentage. The alert fires when the absolute current percentage change is at least this value.

The Telegram message includes the ticker, price, percentage change, and whether the price is pre-market, post-market, or regular.

Set these GitHub Actions repository secrets for `sgkjeajk/stkref`:

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

Telegram Bot API delivery requires a chat ID; it cannot send directly to a phone number. The mobile number is retained as the admin contact field, while the chat ID remains private.
