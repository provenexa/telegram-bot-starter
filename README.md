# Build your own Telegram bot and run it locally

Made for the Thane AI Club, 13 December 2026. The AI is free and runs on your own computer.

## Read first

1. [What a bot can do for a small business](guides/1-telegram-bots-for-your-business.pdf)
2. [What happens behind the bot](guides/2-how-the-bot-works.pdf)
3. [Set up a free AI and your bot](guides/3-set-up-a-free-ai-and-a-bot.pdf)
4. [Sample bills to try](guides/4-sample-bills-to-try.pdf) (made up)

## Two bots to copy

**[starter-bot/my_bot.py](starter-bot/my_bot.py)**: one small file that answers questions from the facts you write. Guide 3 takes you through it.

**[shop-bot](shop-bot)**: the full one. It answers questions, takes orders and turns a photo of a bill into a row in a sheet. Send `/inside` and it explains each step as it works.

## Run the shop bot

1. Follow steps 1 to 4 of guide 3 (the AI, your bot's key, Python).
2. In the `shop-bot` folder, run `pip install pillow` once.
3. Run `python shop_bot.py` and paste your key when it asks.
4. Say hello to your bot. The window shows your id number. Stop it with Ctrl+C, put the number in `ALLOWED = [ ]`, save, and start again.

## Before you use it for real

- The key from BotFather is a password. Never put it in a chat, a screenshot or on GitHub. If it leaks, send `/revoke` to BotFather.
- The bot answers only the people you list.
- Small AI models make mistakes. This one did well in English and Hindi in our tests, but poorly in Marathi. Ask it your own questions first.
- Let a person check anything about money.
- On an older computer, a bill can take a few minutes.
- The shop, the prices and the bills here are made up.

Sumit Jaswal, Founder, Provenexa Research Pvt Ltd, [provenexa.com](https://provenexa.com/?ref=thaneai)

Free to use and change (MIT licence).
