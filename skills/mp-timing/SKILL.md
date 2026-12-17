---
name: mp-timing
description: "Plan the best day and time to post a Facebook Marketplace listing for the item, the season and the user's time zone, plus what to do if it sits (when to drop the price, when to renew), and make calendar reminders. Gets sharper once the user's own buyers' message times are logged. Use for /mp-timing, \"when should I post this\", \"best time to sell\", \"when do people buy\", \"it's not selling\", \"should I lower my price\"."
argument-hint: "[the item, and its price if you have one]"
---

# /mp-timing

A new listing gets its best shot in its first few hours, while it's new. Post it when buyers
are scrolling and you're around to answer, and it sells that week. Post it at 11 pm on a Tuesday
and it starts life already buried.

## The tool

```bash
python3 "${CLAUDE_SKILL_DIR}/when.py" --item "Beats Studio3" --price 70 --lowest 50 --ics beats-reminders.ics
python3 "${CLAUDE_SKILL_DIR}/when.py" --item "oak dresser" --free "weekdays 18-21, sat 9-13"
```

If `${CLAUDE_SKILL_DIR}` isn't filled in, the folder is `~/.claude/skills/mp-timing/`. Python 3,
nothing else. It uses this computer's time zone unless you pass `--tz America/Chicago`, and it reads
the logged buyer times in `~/.claude/marketplace/buyer-times.csv` on its own (`--times` points it at
another file).

## Be straight about what it knows

Facebook doesn't publish when Marketplace buyers browse, and there's no solid study of it. So the
plan starts from three things that hold everywhere, and says so:

1. **People browse in their free time:** weekday evenings after work and weekend mornings.
2. **They pick up when they can:** big things (anything that needs a truck) mostly go on the
   weekend, so post them Thursday or Friday evening, fresh for it.
3. **You have to be there:** the first messages come soon after posting, and buyers often go
   with whoever answers first. Only post when the user can answer for the next couple of hours.

It also skips holidays (fewer pickups), checks the item's season (patio sets in spring, heaters in
fall, gifts before Christmas, gym gear in January), and once there are about 15 logged buyer
messages in `~/.claude/marketplace/buyer-times.csv` (`/scam-spotter` and `/mp-reply` log when
buyers wrote, without names), it plans from the user's own buyers instead.

## Before you run it

1. Know the item, and its price and lowest price if `/mp-price` set them (in
   `~/.claude/marketplace/items.md`). Big or small is worked out from the item; pass `--kind big`
   or `--kind small` if it guesses wrong.
2. Ask when the user can answer messages, if they haven't said ("weekday evenings after 6,
   Saturday mornings"), and pass it as `--free` in 24-hour time: "weekdays 18-21, sat 9-13". An
   open end like "after 6" means until 9 pm. If they say "whenever", leave it out.
3. Write the reminders to the user's current folder with `--ics`, named after the item.

## What to hand back

The tool's panel, as it prints it:

```
WHEN TO POST   Beats Studio3 Wireless · small (fits in a car) · America/New_York
POST IT        Thu Dec 17, 6:30 pm   (buyers browse after work, and it's fresh for the weekend)
BACKUP         Fri Dec 18, 6:30 pm   (buyers browse after work, and it's fresh for the weekend)
FIRST HOURS    Stay near your phone until about 8:30 pm. New listings get their first messages...
SEASON         In season now: gift-type things sell best in November and December.
HOLIDAYS       Skipped: Christmas Eve (Dec 24), Christmas (Dec 25), New Year's Eve (Dec 31)...
IF IT SITS     Sun Dec 20, 6:30 pm   No messages yet? Drop it to $60, or swap in a better first photo.
               Sat Dec 26, 6:30 pm   Renew it if Facebook offers "Renew listing" on it, ... and drop to $50.
               Sat Jan 2, 6:30 pm    Still nothing at $50? It's not the price: new photos, a clearer title...
YOUR BUYERS    0 message times logged so far. After about 15, this plans from when your own buyers write.
REMINDERS      beats-reminders.ics: 4 reminders. Double-click it to add them to your calendar.
```

Then one line on what would change the plan (a storm coming for a snowblower, a move-out deadline,
payday). Don't add the reminders to anyone's calendar yourself: the user opens the file.

## It's not selling

If the user says a listing is sitting, ask how long it's been up, how many messages and offers
it's had, and the price. Then:
- **Messages but no sale:** the price is close; the listing or the replies are the problem. Look
  at the description and the last few chats (`/mp-reply`).
- **No messages in 3 days:** buyers aren't clicking. Drop about 10% (never under the lowest
  price) or change the first photo and the title. Then post or renew at the next good time.
- **Nothing after two weeks at the lowest price:** it's the photos, the title or the season, not
  the price.

## When it's part of "Sell this"

Use the item and prices from `/mp-list` and `/mp-price`, ask nothing you can find there, add the
plan to the listing block, and skip the closing question (the listing asks it once at the end).

## The gate

Nothing here posts, renews or changes a listing. It plans, and makes a reminders file you open
yourself. The last line of every run is the question: **use this plan, or change it?**
