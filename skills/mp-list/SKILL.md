---
name: mp-list
description: "Write a whole Facebook Marketplace listing just from photos of the item: the title buyers search for, the price (from real sold prices), the category, the condition and an honest description, plus which photo goes first. Say \"sell this\" and it also checks the price and plans when to post. Use for /mp-list, \"sell this\", \"list this\", \"write my listing\", \"help me sell my...\", or photos of something to sell."
argument-hint: "[photos, a folder of photos, or \"sell this\"]"
---

# /mp-list

A Marketplace buyer decides in two seconds, from the first photo and the title. Then they read
the description to find a reason not to message you. So the title has to be what they type into
search, and the description has to answer their questions before they ask.

**Nothing gets posted until you do it.** This skill writes the listing. You paste it into
Facebook and press Publish yourself.

## Before you write

1. **Get the photos.** Attached in the chat, or a folder (read every image in it). iPhone photos
   in `.HEIC` that won't open: on a Mac, convert them first with
   `sips -s format jpeg photo.HEIC --out /tmp/photo.jpg`. No photos? Ask for them: 3 to 6 is
   ideal (the whole thing, the label, the details, any damage).
2. **Read `~/.claude/marketplace/seller.md`** for the pickup area, payment and how the user
   writes. If it doesn't exist, ask these four once, then save the answers there:
   - Where should buyers come? (a neighborhood or a public spot, never a home address)
   - When are you usually free for pickups?
   - How do you take payment? (cash in person is simplest)
   - Do you hold items? (most sellers say first come, first served)
   If they say "just go", use: general area only, cash in person, first come first served.
3. **Never invent anything.** Not a model, a size, "barely used", "works perfectly", "smoke-free
   home" or "authentic". If the photos don't show it and the user didn't say it, it doesn't go in.

## Look at every photo

Write down what you can actually see:
- What it is, the brand and the exact model. A logo or label you can read counts. A shape that
  looks like a model doesn't: say "looks like a Beats Studio3, check the label inside the
  headband" and ask.
- Color, size clues, what's included (case, cables, box, manual, parts).
- Wear and damage, photo by photo. Buyers forgive flaws you mention and fight about flaws you
  didn't.

Then ask, in one short list, only what a photo can't show (the ones that apply, four at most):
- Does it work, and how do you know? (turned on today, tested, or not tested)
- The model number, if it isn't readable (tell them where it usually is).
- What comes with it, if the photos don't show it (case, cables, box, parts).
- Measurements, for furniture and anything that has to fit somewhere.
- Anything wrong that isn't in the photos.

Don't ask for a price in that list: say the price check comes next, unless they already have a
price in mind.

## The price

Run `/mp-price` for the item (it checks what the same thing actually sold for) unless the user
already gave a price. If they want a listing right now, write it with `[PRICE]` and say the price
check comes next. Never put the lowest price in the listing.

## Write the listing

- **Title:** what a buyer types into search. Brand, model, the thing, one key detail
  ("Beats Studio3 Wireless Headphones, Black, with Case"). Keep it short enough to read on a
  phone, about 60 characters. No ALL CAPS, no emoji, no "L@@K", no price in the title.
- **Price:** from `/mp-price`.
- **Category:** the closest one in Facebook's menu (say which to look for, like "Electronics").
- **Condition:** pick from Facebook's list (New, Used - Like New, Used - Good, Used - Fair) and
  give the one-line reason from the photos.
- **Description:** short lines, in the user's own way of writing.
  1. What it is, in one line, with the best reason to buy it.
  2. Condition, honestly: what works, and each flaw with the photo it's in. A flaw the user told
     you about that no photo shows still goes in, plainly; suggest a close-up of it in PHOTOS.
  3. What's included.
  4. Measurements, if it's furniture.
  5. Pickup and payment from seller.md: the general area, when you're free, cash or Facebook's
     checkout. Never a home address, phone number or email.
- **Photo order:** which photo goes first (the clearest shot of the whole thing, in good light)
  and one photo worth adding if something's missing (the label, the flaw, a size reference).

## Save it

Save the listing to `~/.claude/marketplace/listings/` as one file per item (`beats-studio3.md`),
holding the block you hand back below, and add its line to `~/.claude/marketplace/items.md`:

```
| Item | List price | Lowest (private) | Status | Listed |
| Beats Studio3 Wireless | $70 | $50 | ready to post | |
```

If the item already has a line, update the prices and keep its Status and Listed date.

`/mp-reply` reads these to answer buyers with the right price and details.

## What to hand back

```
LISTING   Beats Studio3 Wireless (from 3 photos)
TITLE       Beats Studio3 Wireless Headphones, Black, with Case
PRICE       $70
CATEGORY    Electronics
CONDITION   Used - Good   (light scuffs on the right ear cup, photo 3)
DESCRIPTION
  ...the description, ready to paste...
PHOTOS      Lead with photo 2. Add one of the label inside the headband.
LOWEST      $50   private: for you, never in the listing
```

Then: "To post it: Facebook > Marketplace > Create new listing > Item for sale, add the photos,
paste each part, and press Publish."

## "Sell this"

When the user says "sell this" with photos, run the whole thing without stopping to ask
anything you can work out:

1. This skill writes the listing (ask the one-list questions only if the answers change it).
2. `/mp-price` finds what it sold for and sets the price and the lowest price.
3. `/mp-timing` picks when to post and makes the reminders.

Then hand back one block:

```
SELLING   Beats Studio3 Wireless
✓ /mp-list     Listing written from 3 photos
✓ /mp-price    18 real sales: it sells for about $60. List at $70, lowest $50
✓ /mp-timing   Post Thursday 6:30 pm. Reminders made
→ The listing is below, ready to paste. When buyers write, run /mp-reply.
```

## The gate

Nothing here posts. This skill writes and you post. Every run ends with the listing in one block
you can copy, and the last line is the question: **post it, or change it?**
