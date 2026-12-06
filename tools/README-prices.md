# Price sheet

1. Open `Resincraftcode-PRICES.xlsx` (Excel or Google Sheets) and fill the yellow cells.
2. Send the file (or share the Google Sheet link) and ask for the prices to be put in the app.
3. Prices are read with `python3 tools/sheet_to_prices.py Resincraftcode-PRICES.xlsx prices.js`; the app loads `prices.js` after `config.js`.
4. Set the cell on the START HERE sheet to YES to show prices to customers.
`python3 tools/make_price_sheet.py dump.json Resincraftcode-PRICES.xlsx` rebuilds the empty sheet when new items are added.
