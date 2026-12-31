# Trade Learn guide

Trade Learn (`/tools/trade-learn`, **Learn** in the Chart tool's menu) teaches trading and tests a strategy with **fake money**. It never places a real order and never connects to an exchange account.

**Education only. You can lose money.**

## What the backtest says

BTC/USDT, 4H candles, 19 Sep 2017 to 30 Dec 2026, all costs included:

| | Strategy | Buy and hold |
| --- | --- | --- |
| Return, full 9.3 years | **−4.1%** | +1,155.9% |
| Biggest fall, full period | −54.9% | −83.9% |
| Return, last 3 years | +6.3% | +18.3% |
| Biggest fall, last 3 years | −19.5% | −66.3% |

165 closed trades: 64 wins, 101 losses (win rate 38.8%). The strategy **lost money** over the full period and did worse than holding. It is a learning example. Don't trade with it.

How it is counted: each trade uses the whole balance, without borrowed money. Costs are 0.1% fee and 0.05% slippage per side, plus a spread of 0.01 USDT. 16 candles are missing at the source and were skipped.

## Set it up, step by step

You need Docker. Run the commands in the project folder.

### 1. Try it without Telegram

```bash
npm run learn:dry-run
```

This replays the last 500 candles and prints the messages. It saves nothing and sends nothing.

### 2. Make a Telegram bot

1. In Telegram, open **@BotFather** (with the blue check mark).
2. Send `/newbot`, then choose a name and a username.
3. BotFather gives you a **token**. It works like a password: don't share it.

### 3. Make a private channel

1. In Telegram: **New Channel**, give it a name, choose **Private**.
2. Open the channel's settings, **Administrators**, and add your bot. It needs only "Post messages".

### 4. Fill in `.env`

Open the file `.env` in the project folder (no file yet? copy `.env.example` to `.env`). Add your token:

```
LEARN_TELEGRAM_TOKEN=paste-your-token-here
```

Write any message in your channel, then ask the bot for the channel's id:

```bash
npm run learn:channel
```

It shows a number that starts with `-100`. Add it to `.env`:

```
LEARN_TELEGRAM_CHAT_ID=-100...
```

`.env` is never saved in Git. If your token ever leaks, send `/revoke` to BotFather and use the new one.

### 5. Test, then start

```bash
npm run learn:test    # sends one test message to your channel
./server.sh start     # starts the website, and the bot because the token is filled in
npm run learn:logs    # shows what the bot is doing (Ctrl+C to leave)
```

The bot starts counting now. It never adds signals from the past. New signals are rare: the backtest had 1 or 2 a month.

If `./server.sh start` says "port is already allocated", another project uses the same port (5432, 8000 or 3000). Stop that project first.

## How the bot stays honest and safe

- It uses closed candles only, and opens the paper trade at the start of the next candle.
- The backtest and the bot use the same code (`learn/engine.py`). A test checks that they give the same trades.
- The database refuses to change or delete old signals and results.
- Each message is noted **before** it is sent. If the connection breaks and the bot can't know whether a message arrived, it does not send it again. A missing message is better than a double one. The result is still saved, and the error is in the logs.
- Before sending, it checks that the channel is private. If the channel is public, it sends nothing.
- Downloads and refused messages are tried again. After downtime, the bot goes through the candles it missed and marks late messages.

## The database

PostgreSQL, schema `chart`, made by `backend-chart-api/learn/store.py`:

| Table | What is in it | Can it change? |
| --- | --- | --- |
| `learn_signals` | One row per opened paper trade: market, times, entry, stop, target, reason | Never |
| `learn_results` | One row when that trade closes: exit, target or stop, return after costs | Never |
| `learn_tracking` | When tracking began and the price then (for buy and hold) | Never |
| `learn_progress` | The last candle the bot has checked | Yes |
| `learn_messages` | Which messages were sent | Yes |

A signal without a row in `learn_results` is still open. Make a backup now and then:

```bash
docker compose exec postgres pg_dump -U portfolio -n chart portfolio > backup.sql
```

## Hosting and costs

Prices are rough. Check them before you pay for anything.

| Option | Cost | What works |
| --- | --- | --- |
| Your own computer | Free | Everything, while the computer is on. The bot catches up later |
| Website only, on a free static host (for example Cloudflare Pages) | Free | Lessons, quizzes, calculator and backtest. Not the live paper trades |
| Small VPS with this whole project | About $5 to $10 a month | Everything, day and night |
| Your own domain (optional) | About $10 to $15 a year | A nicer address |

Telegram and the price data are free. On a VPS, run `npm run learn:dry-run` first (or the command behind it in `package.json`): some data sources don't answer in every country.

Pushing to `main` on GitHub can publish the site, if the automatic deploy is switched on ([setup guide](setup.md)).

## Price data and the rules in Cambodia

- Prices come from **Binance Vision**, the public data service of Binance. It needs no account. It is also the source of the Chart tool's Bitcoin history.
- Its [terms](https://data.binance.vision/Binance_Vision-Terms_of_Use.pdf) (version 1.1) allow open educational projects that earn no money, with credit. They do **not** allow selling signals or using the data in a paid product. So no paid channel, and ask Binance first if you want ads or anything else that earns money.
- In late 2024, Cambodia [reportedly blocked](https://fintechnews.sg/104671/cambodia/cambodia-crypto/) the websites of 16 exchanges without a local licence, Binance among them. The data address used here answered from Cambodia in December 2026, but we found no official text that says whether using it is allowed.
- This is not legal advice. Before you make the channel public, ask the [SERC](https://www.serc.gov.kh) if sharing free signals needs a licence.

To use another source, write a new adapter (see below) and change `dataSource` in the config.

## Add a market

Everything about a market is in `backend-chart-api/learn/markets.json`. The website and the bot both read it.

| Setting | Meaning |
| --- | --- |
| `id`, `name`, `symbol`, `currency`, `unit` | Names. Don't change an `id` later: saved signals use it |
| `enabled` | `false` = "Coming soon" |
| `dataSource` | `adapter` and `symbol` at the source, plus the credit shown on the site |
| `tradingHours` | `always`, or `weekly` with opening, closing, daily break and time zone |
| `timeframe` | `1h`, `4h` or `1d` |
| `priceDecimals`, `contractSize`, `quantityStep`, `minimumOrder` | Used by the calculator and the messages. `contractSize` is units per 1 of `unit` (gold: 100 ounces per lot) |
| `feePercent`, `slippagePercent` | Per side, in percent |
| `spread` | Buy price minus sell price, in money |
| `overnightCostPercent` | Per night, in percent of the trade |
| `strategy` | The rules and their numbers |

Example: switching on gold, which is already in the file.

1. **Find a data source** that you may use, with 4H gold candles for at least 3 years. If it isn't Binance Vision, add a small class to `backend-chart-api/learn/adapters.py`. A key goes in `.env`, and in `docker-compose.yml` under `learn-bot`.
2. **Fill in every empty setting** with the real costs of a broker. A market with empty costs can't be switched on.
3. **Backtest it on its own.** Never assume that a strategy which works on one market works on another. The website's rules text (`results.strategy` in `en/ui.ts`) describes the Bitcoin strategy, so change it if gold gets other rules.

   ```bash
   docker compose build chart-api
   docker compose run --rm --no-deps chart-api python -m learn.backtest xau-usd
   ```

4. **Save the result for the website**, also if it is bad:

   ```bash
   docker compose run --rm --no-deps -v "$PWD/app/data/tools/trade-learn/backtests:/out" -u "$(id -u)" chart-api python -m learn.backtest xau-usd --out /out/xau-usd.json
   ```

5. Add lessons with `market: 'xau-usd'`, set `enabled` to `true`, run the tests and restart.

Closing times and weekend gaps are already handled: if the price opens past the stop, the trade closes at that worse price.

## Add a language

1. Copy `app/data/tools/trade-learn/en` to, for example, `km`, and translate the text. Keep the `slug`, `market` and `answer` values.
2. Add it to `languages` in `app/data/tools/trade-learn/index.ts`. A missing text is then a build error.
3. Copy `backend-chart-api/learn/locales/en.json` and translate it for the Telegram messages.

The website shows English until you add a language switch. The switch only has to set `language` from `useTradeLearn()` and reload the page's text.

## Tests

```bash
npm test                                         # calculator and lessons
cd backend-chart-api && python -m pytest -q      # rules, bot, database (needs the test setup in setup.md)
```
