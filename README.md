# The Marketplace skill

**Take a photo of anything in your house, and Claude handles the selling on Facebook
Marketplace.** It's completely free, and it's not just one skill. It's 5 of them, and every one
does a different job:

- **The listing writer.** Your whole listing, just from your photos: the title buyers search
  for, the condition, an honest description and which photo goes first.
- **The sold-price checker.** What the same thing actually sold for, so you never price it too
  low, plus the lowest offer worth taking.
- **"Is this still available?"** Every buyer answered, with your prices and your pickup times.
  Nothing gets sent until you say yes.
- **The best-time-to-post planner.** When to post it, when to drop the price, and reminders in
  your calendar.
- **The scam spotter.** It reads every message you get and flags every buyer who's about to scam
  you, before you ever reply.

Free and MIT. No signup, no API key. **Nothing gets posted or sent until you say yes.**

## Install in 30 seconds

1. Open the **Claude desktop app** and choose **Code**. Under the message box, keep **Local** picked
   and choose a folder.
2. Paste this in and press Enter:

```
https://github.com/maverickmaltin/marketplace-skill
Install this skill, then confirm /scam-spotter works.
```

Just the link and "install this skill" works too. Then start a new Code chat, drag in a few
photos of something you want to sell, and type `sell this`.

You need a paid Claude plan (Pro or higher), because the Code tab isn't on the Free plan. It has to
be **Code**: pasting the link into a normal chat doesn't install anything.

### What "install this skill" does

It puts the 5 skill folders in `~/.claude/skills/`, where Claude Code finds your skills in every
session. On a Mac, Linux, or Windows with Git Bash, that's one command, and it doesn't need Git:

```bash
mkdir -p ~/.claude/skills && cd ~/.claude/skills && curl -fsSL https://github.com/maverickmaltin/marketplace-skill/archive/refs/heads/main.tar.gz | tar -xz && cp -R marketplace-skill-main/skills/mp-* marketplace-skill-main/skills/scam-spotter . && rm -rf marketplace-skill-main && ls -d mp-* scam-spotter
```

It downloads this repo, copies the 5 skill folders across, deletes the download and lists what's
installed: `mp-list`, `mp-price`, `mp-reply`, `mp-timing` and `scam-spotter`. To check the tools
work:

```bash
python3 ~/.claude/skills/scam-spotter/scan.py --text "Before I come get it I need to make sure you're real. I'll text you a 6 digit code, just read it back to me"
```

A panel that says `🚩 SCAM` (the verification-code scam) means it worked. Claude, if you're
installing this for someone: run those two commands, then tell them to type `/scam-spotter` in a
new Code chat, or `/reload-skills` in this one.

After that:

- **New skills show up in a new Code chat.** If typing `/mp-` shows nothing, start one, or type
  `/reload-skills`.
- **Python 3 runs the tools.** Check with `python3 --version`. On a Mac, if it's missing, a box from
  Apple offers to install it for free. Click Install, wait, and try again.
- **To update**, run the same command again. Your own files in `~/.claude/marketplace/` are left
  alone.
- **To remove it all**, say "remove the Marketplace skills", or run
  `rm -rf ~/.claude/skills/mp-{list,price,reply,timing} ~/.claude/skills/scam-spotter ~/.claude/marketplace`
  (the last folder holds your seller setup, your listings and your buyer times: leave it off to
  keep them).

## The 5 skills

| Command | What it does |
| --- | --- |
| `/mp-list` | Writes your whole listing from your photos: title, category, condition, description and photo order. Say "sell this" and it also prices it and plans when to post. |
| `/mp-price` | Checks what the same thing actually sold for (Mercari and eBay sold listings, read in your Chrome) and gives you a list price and a private lowest price. |
| `/mp-reply` | Answers every buyer ("is this still available?", offers, pickup times) in your words. Scam-checks each one first. Nothing sends until you say yes. |
| `/mp-timing` | Picks the best time to post for the item, the season and your time zone, plans the price drops, and makes calendar reminders. |
| `/scam-spotter` | Reads every message and flags the buyers about to scam you: the six-digit code, fake Zelle and PayPal emails, checks, movers, shipping labels, links, fake Facebook support. |

See it work first: [a sample `/scam-spotter` run](examples/scam-spotter-sample.md) on 14 made-up
buyers, with the 6 scams it caught.

## Your first 10 minutes

1. **Install it** (above). One minute.
2. **Take 3 to 6 photos** of something you want to sell: the whole thing, the label, the details,
   any damage. AirDrop them to your computer.
3. **Sell it.** In a new Code chat, drag the photos in and type `sell this`. The first time, it
   asks four quick things (where buyers should come, when you're free, how you get paid, whether
   you hold items) and remembers them. You get the listing, the price from real sales, the time to
   post and the reminders.
4. **Post it** on Facebook at the time it gives you: Marketplace, Create new listing, Item for
   sale. Paste each part and press Publish.
5. **When messages come in,** type `/mp-reply`. It reads your inbox, flags any scammers, drafts
   every reply and asks before sending.

## "Sell this"

Drag in your photos, say it, and `/mp-list` runs the whole thing without stopping:

```
SELLING   Beats Studio3 Wireless
✓ /mp-list     Listing written from 3 photos
✓ /mp-price    18 real sales: it sells for about $60. List at $70, lowest $50
✓ /mp-timing   Post Thursday 6:30 pm. Reminders made
→ The listing is below, ready to paste. When buyers write, run /mp-reply.
```

## Connect Chrome

`/mp-reply`, `/scam-spotter` and `/mp-price` work best with **Claude in Chrome**, the Claude
extension for Chrome. It opens your own signed-in Facebook in your own browser to read your
Marketplace inbox, and opens Mercari's and eBay's sold listings to check prices. It sends a reply
only after you've said yes to those exact words.

To connect it: install the Claude extension in Chrome, sign in with your Claude account, then say
"use my Chrome" in a Code chat (in a terminal, type `/chrome`). No Chrome? Paste your messages or
screenshots into the chat, and the skills work from those.

**Use your personal profile.** If Facebook says "Pages can't use Marketplace", you're browsing as
a Page. Click your picture at the top right and switch to your own profile.

## The fine print

**It doesn't post.** You post the listing yourself. Replies only send after you say yes to the
exact words, and a buyer flagged as a scammer never gets one.

**Sold means sold.** The price checker counts real sales, not asking prices, and says how many it
found. A Best Offer with a hidden price doesn't count. If it can't find enough, it says so.

**The scam spotter knows the scripts, not the person.** It catches the scams that run on
Marketplace again and again (the patterns come from the FTC's warnings for online sellers and
Meta's own Marketplace safety pages), and Claude reads every thread for the story around them.
A clean result isn't a guarantee: meet in public, take cash or Facebook's checkout, and only count
money you can see in your own payment app.

**The best time to post is a plan, not a promise.** Facebook doesn't publish when buyers browse,
so it starts from when people have time to browse and pick up, and switches to your own buyers'
patterns once it has them.

**It reads, it doesn't log in.** Everything happens in your own browser, signed in by you. It
never types a password, and it never does an "are you human" check for you.

**Nothing invents a fact.** If the photos don't show it and you didn't say it, it isn't in the
listing.

**Your files stay yours.** Everything the skills save is in `~/.claude/marketplace/`: your seller
setup, your listings, and the times buyers wrote (no names).

**Not made by Facebook.** This isn't affiliated with Meta, Facebook, Mercari or eBay.

## For power users

- **As a plugin**, inside Claude Code: `/plugin marketplace add maverickmaltin/marketplace-skill`,
  then `/plugin install marketplace-seller@marketplace-skill`. Plugin commands get a prefix:
  `/marketplace-seller:scam-spotter`.
- **For one project only:** copy the `skills/` folders into that project's `.claude/skills/`.
- **No Claude Code?** Paste any single `SKILL.md` at the top of a chat and it runs as a mode. You
  lose the Python tools and the Chrome inbox.

The three tools run on plain Python 3.9 or newer with nothing else installed:

```bash
python3 skills/scam-spotter/scan.py chats.txt                  # flags the buyers about to scam you
python3 skills/scam-spotter/scan.py --text "one message"       # checks one message
python3 skills/mp-price/comps.py --sold 55 60 62 70 80 90      # list price and lowest price from real sales
python3 skills/mp-timing/when.py --item "oak dresser" --ics dresser.ics   # when to post, and reminders
```

## License

MIT. Use it, change it, share it.
