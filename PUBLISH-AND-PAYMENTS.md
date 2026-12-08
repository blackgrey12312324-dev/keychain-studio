# How to publish the website and get paid (step by step)

Your site is plain files (HTML, JS, images). There is no server, so publishing is free and payments work through chat plus PromptPay.

## Part 1. Publish the website (GitHub Pages, free)
1. Open https://github.com/blackgrey12312324-dev/keychain-studio and sign in.
2. Make sure the newest version is on the `main` branch (ask Claude: "merge it").
3. Go to Settings, then Pages. Under "Build and deployment" choose Deploy from a branch, branch `main`, folder `/ (root)`, and press Save.
4. Wait 1 to 3 minutes. Your site is at https://blackgrey12312324-dev.github.io/keychain-studio/ . Open it on your phone and refresh.
5. Optional own address (for example resincraftcode.com): buy the name at a registrar, then in Settings, Pages, "Custom domain" type it and follow the DNS steps GitHub shows. Tick "Enforce HTTPS".
6. Every time you change something, it goes live again a few minutes after it is merged into `main`.

## Part 2. Get paid (start simple, add cards later)
### Step A. PromptPay (free, works today)
1. In your banking app turn on PromptPay with your phone number (or ID). Get your PromptPay QR from the app ("My QR").
2. The site already tells customers that after they send the order you confirm the price and send payment details. When someone sends an order on Instagram:
   - reply with the final price (the site's estimate plus anything you agreed),
   - send your PromptPay QR (a screenshot) or your bank account,
   - ask them to send the transfer slip,
   - start the piece when the money arrived.
3. For bigger or made to order pieces (canvases, chess, gifts) ask for a deposit first, for example half now and half before sending.
4. Keep a simple list: order, price, paid yes/no, date. A Google Sheet is enough.

### Step B. Cards online (optional, later)
The website cannot take card payments by itself. The easy way without a developer is a payment link:
1. Create a business account with a payment provider that works in Thailand, for example Stripe (stripe.com) or a Thai provider such as Opn Payments (opn.ooo, formerly Omise) or 2C2P. Check on their site that your business type and your bank are supported.
2. Verify your identity and add your Thai bank account. This is where the money is paid out to you.
3. Create a Payment Link for the amount. Send the link to the customer in the chat. They pay by card (some providers also offer PromptPay QR) and the payout reaches your bank in a few days, minus the fee (usually around 3 to 4 percent).
4. Later, if you want a "Pay now" button on every shop card, ask Claude to add one that opens the right payment link for each item.

### Step C. Basic safety
- Never put passwords or card numbers on the site.
- Only give your PromptPay QR in your own chat, to people who ordered.
- Save every slip and confirmation until the piece is delivered.

## What you can do right now
Publish (Part 1), switch on PromptPay (Step A), and tell customers to message you on Instagram @resincraftcode.
