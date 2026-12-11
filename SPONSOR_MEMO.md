# Memo: Continuing Broadway Concierge

**To:** Professor (project sponsor) · **From:** Ciara Butler · **Re:** Continuing Broadway Concierge for three months
**Date:** Dec 10, 2026 · **Product:** Broadway Concierge ([live app](https://building-with-ai-f26.github.io/cb5646-broadway-recommender/app/) · [Product Page](https://building-with-ai-f26.github.io/cb5646-broadway-recommender/)) · **Builder:** Ciara Butler

---

## 1. Executive Call: `INVEST`

I recommend continuing Broadway Concierge through mid-March 2027 for $106.51 in total. The product works and is cheap to run. What it lacks is outside users and a way to pay for itself.

---

## 2. Real Usage & Evidence

### Why continue

The hard part is built and tested; the unproven part is demand. Picking a show for a group means juggling 37 shows, $50–$450 seats, age limits, closing dates and lotteries across many sites. Broadway Concierge turns one sentence into three shows that fit, with a reason, an honest heads-up and links to official tickets or a lottery.

- **It works.** The live web app is free and public, with the catalog refreshed to include the Dolly Parton show for its first preview. On 10 fixed test requests it went from 1 of 10 passing all four quality rules to 10 of 10.
- **It is safe to run.** Keys stay in environment variables, Claude calls are rate-limited behind a $10 monthly cap, and a bad release rolls back in 1 minute 16 seconds.
- **It is not yet proven.** PostHog shows 23 visitors and 54 sessions, mostly my own testing, and 0% week-one return for the first cohort. Three months is enough to learn whether real theatergoers use it.

PostHog detail (last 30 days, to Dec 6): the live web app logged 109 pageviews, 171 answers and 151 sets of picks; the Claude-powered Streamlit app logged 7 opens and 4 sets of Claude picks. Screenshots are on the Product Page. Where it got stuck or broke is in section 4.

---

## 3. Total Cost of Ownership (TCO) & Unit Economics

**Sprint to date (from the Build Log):**

| Cost Category | Actual Spend | Notes |
| :--- | :--- | :--- |
| **Coding Agent / Build Tokens** | $43.56 | Claude subscription, November and December ($21.78 each) |
| **Runtime Inference / API Calls** | about $7 | $6 in November, under $1 in December. Avg about $0.075 per Claude request; $0 per web-app request |
| **Hosting & Infrastructure** | $0 | GitHub Pages and PostHog free plans |
| **Builder Hours** | 22 hrs | 4, 4, 5 + 1, 4 and 4 hours across Builds 1 to 5 |
| **Total Sprint Cost** | **about $50.56 + 22 hrs** | $49.56 plus under $1 of API calls |

### Fixed costs

Fixed costs are $76.51 for three months, whether one person uses it or a thousand.

| Item | Per month | 3 months | Note |
| --- | --- | --- | --- |
| Claude subscription | $21.78 | $65.34 | What I build and maintain with |
| Hosting (GitHub Pages) | $0 | $0 | Free for a public repo |
| Domain (.com) | about $0.93 | $11.17 | One year, paid once; [at cost through Cloudflare Registrar](https://hackceleration.com/labs/cheap/domain-registrar) |
| Analytics (PostHog) | $0 | $0 | Free plan covers current traffic |
| **Total** |  | **$76.51** |  |

The domain is optional; it makes the link easier to share and print than the GitHub address.

### Variable costs

A recommendation costs $0 on the built-in rules, about $0.075 on Claude Sonnet 5.5, and about $0.004 on Claude Haiku 5.5. On Sonnet, 83% of the cost is input: the 31,051-token prompt ($0.062), against $0.013 for the 1,263 tokens Claude writes back (measured Dec 6). Prices are [Anthropic's list prices](https://platform.claude.com/en/docs/about-claude/pricing): Sonnet 5.5 at $2 in and $10 out per million tokens, Haiku 5.5 at $0.10 and $0.50.

| Engine | Per recommendation | Per visit (2.6 sets of picks) | Picks per $10 | Status |
| --- | --- | --- | --- | --- |
| Built-in rules (public web app) | $0 | $0 | Unlimited | Live; 10 of 10 on the eval |
| Claude Haiku 5.5 | $0.004 | $0.01 | About 2,700 | Priced; needs the live eval |
| Claude Sonnet 5.5, catalog cached | $0.018 on a cache hit, $0.090 on a miss | $0.05 when busy | About 550 when busy | Needs the prompt change and steady traffic |
| Claude Sonnet 5.5 (today) | $0.075 | $0.19 | About 130 | Live in the Streamlit app |

The eval has so far scored the built-in rules, not Claude live, so I price Haiku as the candidate and keep Sonnet until Haiku matches it. The 2.6 sets of picks per visit comes from PostHog (139 sets in 54 sessions) and is mostly my own testing. Free visitors stay on the rules, so the $10 monthly cap bounds all Claude spending.

---

## 4. What Broke (and How I Recovered)

- **Claude's picks silently replaced (caught by a live run, missed by tests).** The prompt grew to 31,051 tokens and Claude's answer was cut off at 1,500 tokens, so the app quietly showed catalog picks instead. Fix: a 4,000-token budget, a visible note (and PostHog event) whenever a pick comes from the catalog, and a new offline test that feeds a cut-off reply. It also corrected the cost per request from 2 cents to about 7.5.
- **Crash on every live request.** The model began sending a thinking block before the answer, and the app read only the first block. Fixed by reading every text block.
- **Stale catalog (deterministic data bug).** A closed show could still be recommended within a week. Entries now carry a checked date, and a weekly task refreshes shows, deals and lotteries.
- **Output quality (caught by the eval).** Only 1 of 10 test requests passed all four rules at first; fixes brought it to 10 of 10. A request to "want to see X" was misread as already seen; it now puts X in the picks.
- **Ops.** Claude lost push access to GitHub on Dec 5, so changes now go through patches I push myself. A rollback drill put a reverted release live in 1 minute 16 seconds.

---

---

## 5. Risks & Next 30 Days

**Risks:** Demand is unproven (no confirmed outside users yet). Claude cost grows with traffic, bounded by the $10 monthly cap and a per-visitor rate limit. The catalog goes stale fast, and the weekly update still can't push until GitHub access is restored. Paid placements could erode trust if they look like recommendations. The next 30 days are the Jan 15 milestone below.

### What I realistically need

I do not need more "AI"; I need money for model calls, one evaluation run, and a plan to cover costs. Broken down:

1. **API money for Claude picks.** Claude ranks shows and writes the reasons in the Claude version. Each recommendation costs about $0.075 today on Claude Sonnet 5.5. The free web app uses built-in rules instead.
2. **A cheaper model, chosen by evals.** Claude Haiku 5.5 would cost about $0.004 per recommendation, roughly 20 times less. Before switching, I would re-run my 10-request eval against both models live, for under $1. Haiku ships only if it keeps 10 of 10.
3. **A cheaper prompt.** Today's prompt is 31,051 tokens, mostly the show catalog. Sending the full catalog first and the person's request last lets Claude reuse it from cache when requests come close together.
4. **A plan to pay for itself.** Two options to test: a clearly labeled "Promoted" slot on the first screen, before any answers, sold to a show; and ticket-seller affiliate links. Promoted shows never change the personalized picks. Neither earns much until traffic grows, so users come first.

### Domain expertise

I need two kinds of expertise, neither of them technical.

- **Broadway marketing or ticketing.** Someone who has bought or sold show advertising: would a show pay for a promoted slot, what is it worth per month, and how do sellers' affiliate programs work?
- **Advertising disclosure.** A marketing or law faculty member, for one conversation on how to label paid placements so a promoted show is never mistaken for a recommendation.

Pick quality I can test myself with regular theatergoers; that needs users, not an expert.

### Stakeholder meetings

Your help would matter most for the first meeting; I can request the others myself.

| Who | Why | Your help |
| --- | --- | --- |
| Broadway marketing or ticketing | Test the promoted-slot idea and its price before I build it | An introduction |
| A show's marketing agency (for example, a show in previews such as Dolly) | The likely buyer of a promoted slot | An introduction if the alum cannot make one |
| Ticket sellers' affiliate teams (TodayTix, Broadway Direct, Lucky Seat) | Affiliate terms, and permission to keep linking their lotteries | None; I will apply directly |
| TDF, the nonprofit behind TKTS | Reaching budget-minded theatergoers as first users | None; I will write to them |

### The ask and milestones

I ask for $106.51 over three months: $76.51 in fixed costs plus up to $30 of Claude calls ($10 a month, capped). I also ask for one introduction to an alum in Broadway marketing or ticketing, and one conversation on disclosing paid placements.

1. **By Jan 15:** run the live eval on Sonnet and Haiku, and switch to Haiku if it scores 10 of 10. Point the domain at the app and keep the weekly catalog update.
2. **By Feb 15:** reach 50 outside users who get picks, tracked in PostHog with ticket and lottery clicks, and interview three of them.
3. **By Mar 15:** put a price on the promoted slot with at least two shows or agencies.

If I miss 50 outside users or no show is interested, I stop paid work and keep the free app running as a portfolio piece at $0 a month.
