---
name: mp-price
description: "Check what the same item actually sold for (real sold listings, not asking prices) and set a list price and a private lowest price, so you never price it too low. Reads Mercari's and eBay's sold listings in the user's own Chrome (Claude in Chrome), plus what's for sale nearby on Marketplace, then runs the numbers. Use for /mp-price, \"what's this worth\", \"how much should I sell this for\", \"price check\", \"what did it sell for\", \"am I pricing this too low\"."
argument-hint: "[the item, as exact as you can: brand, model, condition]"
---

# /mp-price

What people are asking means nothing: anyone can ask $200. What the same thing actually sold for
is the price. This skill only counts real sales, and says so when it can't find enough.

## The tool

```bash
python3 "${CLAUDE_SKILL_DIR}/comps.py" --item "Beats Studio3 Wireless" --sold 55 60 62 70 75 80 --asking 65 90
python3 "${CLAUDE_SKILL_DIR}/comps.py" sales.txt --item "Beats Studio3 Wireless" --sources "Mercari, eBay"
```

If `${CLAUDE_SKILL_DIR}` isn't filled in, the folder is `~/.claude/skills/mp-price/`. Python 3,
nothing else. A sales file has one sale per line, price first: `$62 | 2026-12-03 | Mercari | black, with case`.

## 1. Pin down the exact item

Brand, model, version, size or storage, color if it matters, condition, what's included. If the
model isn't known, ask, or read it from the photos (`/mp-list` may already have it in
`~/.claude/marketplace/items.md`). The version is the price: a Studio3 and a Studio Pro are
different numbers.

## 2. Find real sales

Aim for 8 or more matching sales, the newer the better. Use the user's own Chrome (tools named
`mcp__claude-in-chrome__*`; load them with ToolSearch if you need to). Open a new tab for each
search and close your tabs when you're done.

1. **Mercari, sold:** `https://www.mercari.com/search/?keyword=WORDS&itemStatuses=2`. Public, no
   sign-in. Each result says SOLD. The first price is what it sold for; a second, higher price
   is what it was listed at before the seller dropped it.
2. **eBay, sold:** `https://www.ebay.com/sch/i.html?_nkw=WORDS&LH_Sold=1&LH_Complete=1`. eBay
   may ask the user to sign in or to prove they're human before it shows sold items. Never sign
   in for them, type a password or do the check yourself: ask the user to do it in that tab, then
   carry on. A price in green is a sale. A price crossed out means a Best Offer was accepted and
   the real price is hidden: don't count it.
3. **Specialist sites, when they fit:** video games, consoles, LEGO and trading cards on
   PriceCharting; phones and laptops on Swappa; sneakers on StockX. Only count what the page
   says sold.
4. **What's for sale nearby (asking prices, not sales):** search Facebook Marketplace for the
   same item. It shows what buyers near the user can get instead. If Facebook says "Pages can't
   use Marketplace", the user is on a Page: ask them to switch to their personal profile (their
   picture at the top right). If it wants a login, they log in themselves.

**No Chrome?** Ask the user to open the Mercari or eBay app, search the item, filter to Sold, and
paste or screenshot the results. Or use web search, and label any number you can't tie to one real
sale as an estimate, not a sale.

## 3. Keep only true matches

Same model and version, similar condition, one item (not a lot or a bundle, unless theirs is),
working (not "for parts"). Note anything that changes the value either way (case included,
special edition, damage). Write each kept sale on its own line, price first, with the date if
you saw one and where it sold. Say how many you left out and why.

## 4. Run the numbers

Pass the kept sales with `--sold` (or a file), the nearby asking prices with `--asking`, and
where the sales came from with `--sources`. The tool drops any price far outside the rest (often
none), then gives:
- **It sells for:** the typical real sale price and the middle half of sales.
- **List it at:** about 10% above typical, rounded to a price people like, so there's room to
  haggle.
- **Lowest to take:** the low end of what it really sells for. Below this, the user is pricing it
  too low. It's private: it never goes in the listing or a message.
- **Confidence:** HIGH with 8+ sales, MEDIUM 4-7, LOW under 4 (and it says so).

If something nearby is cheaper, the tool says whether to match it or let theirs sell first.

## What to hand back

```
PRICE CHECK   Beats Studio3 Wireless
Real sales     18 used   from Mercari (Sold), checked Dec 17
It sells for   $60 typically   (middle half: $52 to $76)
LIST IT AT     $70
LOWEST TO TAKE $50   private: never put this in the listing
Nearby         4 for sale near you, asking $65 to $120 (asking prices, not sales)
Confidence     HIGH
```

Then the 3 to 5 sales closest to theirs, each with where it sold, so the user can check them.
Save the list price and the lowest price to the item's line in `~/.claude/marketplace/items.md`
(update it if it's there, add it if not).

## When it's part of "Sell this"

Use the item `/mp-list` worked out from the photos, ask nothing you can find there, put the price
into the listing, and skip the closing question (the listing asks it once at the end).

## If Python is missing

If `python3` isn't found, or a Mac offers to install developer tools, ask the user to click
**Install**, wait, then run it again. Or work out the typical price (the middle sale) by hand and
say you did.

## The gate

Nothing here posts or messages anyone. It reads public listings and does the math. Every run ends
with the price block, and the last line is the question: **use this price, or change it?**
