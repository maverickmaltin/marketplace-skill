# The Marketplace agent skill

**Connect Claude to Facebook Marketplace, and it sells your stuff for you.** Thirteen free Claude
skills, each doing a different job:

- **The listing writer:** your whole listing from your photos: the title buyers search for, the
  condition and an honest description.
- **The price checker:** what that exact thing actually sold for recently, and what it's listed
  for near you, so you never price it too low.
- **The photo studio:** turns your own photos into professional product photos, with the item
  kept exactly as it is.
- **"Is this still available?":** every one answered, with your price and your pickup times.
- **The house scanner:** photos of a room, and it tells you what's actually worth selling and for
  how much.
- **The negotiator:** sets up **Claude Duet** to go through your Marketplace messages and negotiate
  with every buyer for you. It counters lowball offers, holds out for your price and sets up the
  pickup with whoever offers the most. You set the lowest price it can take, and it's told to show
  you every reply before it's sent.

Plus a pickup scheduler, the best time to post, a relister, a cross-poster for eBay, OfferUp and
Craigslist, a bundle builder, a flip finder and a sales tracker.

Free, MIT. No signup, no API key. **It never posts a listing for you, and it's set up to wait
for your yes before any buyer gets a reply.** The photo studio uses your own Higgsfield credits and asks
before spending any.

## Install in 30 seconds

1. Open the **Claude desktop app** and click **Code**. Under the message box, keep **Local**
   picked and choose a folder.
2. Paste this link and say **install this skill**:

```
https://github.com/maverickmaltin/marketplace-skill
install this skill
```

3. **Answer its questions.** It asks one at a time: what you're selling, the lowest you'd take, where
   buyers pick up, when you're free and how you get paid.
4. **Paste one message into Claude Duet.** It opens Duet for you and hands you the message, already
   filled in with your answers. Paste it and press Enter, and that's the setup done.

Then start a new Code chat, drag in a few photos of something else you want to sell, and type
`sell this`.

You need a paid Claude plan (Pro or higher), because the Code tab isn't on the Free plan. It has to
be **Code**: pasting the link into a normal chat doesn't install anything.

> **Claude, when someone says "install this skill":** run the install command below, show them the
> 13 skills in a short list, then read `~/.claude/skills/negotiator/setup.md` and start that setup
> with them in the same chat, one question at a time.

### What "install this skill" does

It puts the 13 skill folders in `~/.claude/skills/`, where Claude Code finds your skills in every
session. On a Mac, Linux, or Windows with Git Bash, that's one command, and it doesn't need Git:

```bash
mkdir -p ~/.claude/skills && cd ~/.claude/skills && curl -fsSL https://github.com/maverickmaltin/marketplace-skill/archive/refs/heads/main.tar.gz | tar -xz && cp -R marketplace-skill-main/skills/mp-* marketplace-skill-main/skills/negotiator . && rm -rf marketplace-skill-main && ls -d mp-* negotiator
```

It downloads this repo, copies the 13 skill folders across, deletes the download and lists what's
installed: the twelve `mp-` skills and `negotiator`. To check the tools work:

```bash
python3 -I ~/.claude/skills/negotiator/market.py flip --item "Aeron chair" --buy 150 --sold 420 455 390 510
```

A panel that says `GREAT` means it worked.

After installing:

- **New skills show up in a new Code chat.** If typing `/mp-` shows nothing, start one, or type
  `/reload-skills`.
- **Python 3 runs the tools.** Check with `python3 --version`. On a Mac, if it's missing, a box
  from Apple offers to install it for free. Click Install, wait, and try again.
- **The negotiator runs in Claude Duet** (next section). The price checker, the relister, the
  cross-poster and the flip finder use **Claude in Chrome**, and so does the negotiator if you
  can't get Duet.
- **To update**, run the same command again. Your own files in `~/.claude/marketplace/` are left
  alone.
- **Had the first version (5 skills)?** Run it again, then remove the two old ones:
  `rm -rf ~/.claude/skills/mp-reply ~/.claude/skills/scam-spotter`. The negotiator replaces them.
- **To remove it all**, run
  `rm -rf ~/.claude/skills/{negotiator,mp-list,mp-price,mp-photos,mp-available,mp-scan,mp-pickup,mp-timing,mp-relist,mp-crosspost,mp-bundle,mp-flip,mp-sales} ~/.claude/marketplace`
  (the last folder holds your rules, prices, listings and sales: leave it off to keep them).

### Other ways to install

- **As a plugin**, inside Claude Code: `/plugin marketplace add maverickmaltin/marketplace-skill`,
  then `/plugin install marketplace-agent@marketplace-skill`. Plugin commands get a prefix:
  `/marketplace-agent:negotiator`.
- **For one project only:** copy the `skills/` folders into that project's `.claude/skills/`
  instead.
- **No Claude Code?** Paste any single `SKILL.md` at the top of a chat and it runs as a mode. You
  lose the tools and the Chrome inbox, which is most of the point of the negotiator.

## Claude Duet does the negotiating

[Claude Duet](https://claude.com/product/claude-duet) is a separate Claude app. It comes with Pro, Max, Ultra and Team plans at no extra cost. The setup walks you
through it, and here's the whole thing:

1. **Open Duet** at [claude.ai/duet](https://claude.ai/duet) and sign in with the same Claude
   account. There's also an app for iPhone, Android and Macs with Apple silicon.
2. **Get Chrome ready.** Log in to Facebook in Google Chrome yourself, as your own profile, with the
   free [Claude in Chrome](https://support.claude.com/en/articles/12012173) extension added and
   signed in to the same Claude account.
3. **Paste your message.** Say `make my Duet message` in the Code tab any time. You get one message
   with your prices, your pickup spot, your free times and every negotiating rule in it. Duet
   doesn't need the skill installed: everything it needs is in the message.
4. **Approve the replies.** The message tells Duet to show you a numbered list first: who wrote, what
   they said and what it wants to say back. Say "send them all", "send 1 and 3", or tell it what to change.

Keep your computer awake and Chrome open while it works. Facebook might not let Duet in. If that
happens, paste your buyers' messages into Duet instead, or say "do it here" in the Code tab.

New item or new price? Say `make my Duet message` again and paste the new one into the same Duet chat.

**Can't get Duet?** It isn't available yet on plans billed in the UK, Switzerland or the EEA. Say
"do it here", and the same negotiator runs in the Code tab through your Chrome instead.

## Connect Chrome

Claude works in your own Chrome, where you're already logged in to Facebook. It uses the free
[Claude in Chrome](https://support.claude.com/en/articles/12012173) extension, which comes with paid
Claude plans.

1. In Chrome, add **Claude in Chrome** from the Chrome Web Store and sign in with the same Claude
   account.
2. In the Claude app, click **Plugins** on the left (**Customize** on some accounts), then
   **Connectors**, and switch on **Claude in Chrome**.
3. Log in to Facebook in that Chrome yourself, as your personal profile.

To negotiate right in the Code tab instead of Duet, start a new Code chat and say:

> Do it here: go through all my Marketplace messages, negotiate with every buyer for the highest
> price you can get, and set up a pickup with whoever offers the most.

It reads every conversation, works out the right move for each buyer, writes each reply in your
words, checks it against your rules and shows you the list. It sends the ones you say yes to.

If Claude opens its own built-in browser instead, Facebook won't be logged in: say "use my
Chrome", or set **Preferred browser** to Chrome in the app's Settings. In Claude Code in a
terminal, start it with `claude --chrome`. If Facebook says "Pages can't use Marketplace", you're
browsing as a Page: click your picture at the top right and switch to your own profile.

## Connect Higgsfield (for the photo studio)

The photo studio makes the product photos with [Higgsfield](https://higgsfield.ai). If Higgsfield
is already connected to your Claude, there's nothing to do. If not, the skill walks you through
it the first time:

1. In the Claude app, click **Plugins** (**Customize** on some accounts), then **Connectors**.
2. Click **Add**, choose **Custom connector**, name it Higgsfield and paste
   `https://mcp.higgsfield.ai/mcp`.
3. Click **Connect**, sign in to Higgsfield, and start a new chat.

**It uses your Higgsfield credits:** about 1.5 credits a photo (December 2026). It tells you the
cost and asks before making any. No Higgsfield? It gives you a free way to do it with ChatGPT or
Gemini instead.

## Try these first

| Say this | What you get |
| --- | --- |
| Drag in photos, then `sell this` | The whole listing, the price from real sales, a studio photo if you want one, and when to post |
| `Make my Duet message` | One message to paste into Claude Duet, with your prices, pickup spot and every rule filled in, so it negotiates with every buyer |
| `/mp-scan` + photos of a room or closet | Everything worth selling, roughly what it's worth, what to bundle and the three to list first |
| *What did this actually sell for?* + the item | Real sold prices, a list price and your private lowest |
| `/mp-photos` + your photos | Clean product photos, checked against your real ones |
| *Find me flips near me under $200* | Underpriced things near you, ranked by profit after fees |
| *How much have I made?* | Every sale, your totals and how close you got to your asking prices |

See it work first: [a sample negotiator run](examples/negotiator-sample.md) on made-up buyers.

## The 13 skills

| Command | What it does |
| --- | --- |
| `/mp-list` | **Listing writer.** The whole listing from your photos: the title buyers search for, category, condition, an honest description and the photo order. "Sell this" runs the price and timing too, and offers a studio photo. |
| `/mp-price` | **Price checker.** What that exact thing sold for recently (eBay sold listings, plus Mercari) and what it's listed for near you on Marketplace, read in your Chrome. Gives a list price and a private lowest price. |
| `/mp-photos` | **Photo studio.** Professional product photos from your own photos with Higgsfield: clean background, better light, square crop. The item stays exactly as it is, scratches and all, and your real photos stay in the listing. |
| `/mp-available` | **"Is this still available?"** Answers every one with your price, your pickup times and where. |
| `/negotiator` | **The negotiator.** Sets up Claude Duet to answer your buyers, counter lowball offers, hold out for your price and set up the pickup with whoever offers the most. It's told to show you every reply first and never go below your lowest price. No Duet? It does the same job right here. |
| `/mp-scan` | **House scanner.** Photos of a room, closet or garage, and what's worth selling and for how much. |
| `/mp-pickup` | **Pickup scheduler.** A time and a public spot with the buyer, in your calendar. |
| `/mp-timing` | **Best time to post.** When to post so more buyers see it, with calendar reminders. |
| `/mp-relist` | **Relister.** Drops the price on the plan you set (like 10% a week, never under your lowest) and renews listings that aren't selling. |
| `/mp-crosspost` | **Cross-poster.** The same listing on eBay, OfferUp and Craigslist, filled in for you, stopping before the last button. |
| `/mp-bundle` | **Bundle builder.** Groups small stuff into bundles that sell faster, priced so you never go under your lowest. |
| `/mp-flip` | **Flip finder.** Things near you listed for far less than they sell for, ranked by profit after fees. |
| `/mp-sales` | **Sales tracker.** Everything you sold and what you made, by month, with flip profit. |

## How the negotiator works

You set your rules once. It follows them every time:

- **Your lowest price is the floor.** It never offers or accepts less, and no buyer ever sees it.
- **It counters in steps.** A lowball gets a counter near your price, then a smaller step, then a
  final offer, then a friendly "it's here if you change your mind".
- **Whoever offers the most gets the pickup.** Everyone else goes on a backup list. If the pickup
  falls through, it asks you before going to the next buyer.
- **Pickups happen where and when you said.** Your public spot and your free times (big furniture
  from your home, with the address sent by you). Each pickup goes in your calendar.
- **It asks you about anything outside your rules:** trades, shipping, delivery, holds, other
  items, or a question the listing doesn't answer.
- **It doesn't answer the classic scams.** A buyer who asks for a code sent to your phone, sends a
  link, wants to pay by check or gift card, or sends someone else to collect gets no reply, and
  you get told why.
- **What never goes in a reply:** your lowest price as anything but a final offer, a phone number, a
  home address, a payment you don't take, or a made-up buyer.

These rules are the same in both places. In Duet, they're all written into your message. In the Code
tab, a small tool also checks the math and every reply before you see it.

**Autopilot is for the Code tab only, and it starts off:** it shows you every reply and sends after
your yes. Say "autopilot on" and it sends the replies your rules allow, one at a time like you would,
and asks you about the rest. Say "autopilot off" any time. To keep it going while your computer is
on: `/loop 30m /negotiator`.

## The tools

Four small tools do the math, on plain Python 3.9 or newer with nothing to install:

```bash
python3 -I skills/negotiator/market.py duet --copy              # your message for Claude Duet
python3 -I skills/negotiator/market.py plan inbox.json          # the right move for every buyer
python3 -I skills/negotiator/market.py check 1 "Yes, it's still available"   # checks a reply against your rules
python3 -I skills/mp-price/comps.py --sold 55 60 62 70 80 90    # list price and lowest from real sales
python3 -I skills/mp-timing/when.py --item "oak dresser" --ics dresser.ics   # when to post, with reminders
python3 -I skills/mp-photos/studio.py prompt                    # the photo studio's keep-it-real prompt
```

`market.py` also runs the pickups, price drops, bundles, flips, the house scan and your sales
(`python3 -I skills/negotiator/market.py --help`).

## The fine print

**It never posts a listing.** You post. The cross-poster fills in eBay, OfferUp and Craigslist and
stops before the last button.

**The negotiator sends real messages, after you say yes.** It replies to buyers who messaged you
first, inside your rules, one message at a time. Sending lots of messages fast can get an account
limited, so it doesn't. Use it on your own account, for your own stuff. Your message
tells Duet to follow your rules and check with you first, but it's an AI and can make mistakes. Read
each reply before you approve it, and watch the first round.

**Sold means sold.** The price checker counts real sales, not asking prices, and says how many it
found. Prices near you are shown as asking prices. If it can't find enough sales, it says so.

**The photo studio doesn't fake it.** It changes the background and the light, not the item.
Claude checks every photo against your real one and throws out any that changed the item, and
your real photos always go in the listing too.

**The flip finder only reads.** It never messages a seller or buys anything, and profit is an
estimate from past sales.

**It never logs in for you.** Everything happens in your own browser, signed in by you. It never
types a password or does an "are you human" check.

**Nothing invents a fact.** If the photos don't show it and you didn't say it, it isn't in the
listing.

**Your files stay yours.** Everything is saved on your computer in `~/.claude/marketplace/`: your
rules, prices, listings, deals and sales.

**Not made by Facebook.** This isn't affiliated with Meta, Facebook, eBay, Mercari, OfferUp,
Craigslist or Higgsfield.

## License

MIT. Use it, change it, share it.
