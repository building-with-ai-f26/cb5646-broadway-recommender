# Output-quality eval

## Web app (built-in recommender, free)

Scored 2026-11-29 against 10 sample requests (today = 2026-11-29).

| Rule | Passed |
|---|---|
| R1 Grounded in their input | 7/10 |
| R2 Facts from the catalog | 10/10 |
| R3 Specific trade-offs, right format | 5/10 |
| R4 Honest about bad or missing input | 10/10 |

| Case | Picks | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|
| date-night | Maybe Happy Ending, The Fantasticks, The Great Gatsby | ✅ | ✅ | ❌ | ✅ |
| kids-6 | Aladdin, The Lion King, Now You See Me Live | ✅ | ✅ | ❌ | ✅ |
| friends-laugh | The Lost Boys, It's a Wonderful Life: A Live Radio Play, Schmigadoon! | ✅ | ✅ | ❌ | ✅ |
| first-time-solo | It's a Wonderful Life: A Live Radio Play, Here There Are Blueberries, Other Desert Cities | ✅ | ✅ | ❌ | ✅ |
| family-matinee | The Fantasticks, & Juliet, SIX The Musical | ❌ | ✅ | ❌ | ✅ |
| no-intermission-play | (asks for answers) | ❌ | ✅ | ✅ | ✅ |
| toddler | Blue Man Group: A New Holiday Surprise, Aladdin, The Lion King | ✅ | ✅ | ✅ | ✅ |
| under-30-tomorrow | The Great Gatsby, SIX The Musical, The Fantasticks | ❌ | ✅ | ✅ | ✅ |
| vague | (asks for answers) | ✅ | ✅ | ✅ | ✅ |
| nonsense | (asks for answers) | ✅ | ✅ | ✅ | ✅ |

**Why each failure failed**

- date-night · R3: Maybe Happy Ending: caution isn't a real trade-off ('Tickets are listed as on sale only through Nov 22, 2026. Confirm dates before planning.')
- date-night · R3: Maybe Happy Ending: caution is out of date (mentions through Nov 22, 2026)
- date-night · R3: The Fantasticks: caution isn't a real trade-off ('Opened Nov 16, 2026.')
- kids-6 · R3: all 'why it fits' lines are the same sentence
- friends-laugh · R3: all 'why it fits' lines are the same sentence
- first-time-solo · R3: Here There Are Blueberries: caution isn't a real trade-off ('Very new. Scheduled to open Nov 9, 2026.')
- first-time-solo · R3: Here There Are Blueberries: caution is out of date (mentions to open Nov 9, 2026)
- first-time-solo · R3: all 'why it fits' lines are the same sentence
- family-matinee · R1: read timeOfDay as None, person said 'matinee'
- family-matinee · R3: The Fantasticks: caution isn't a real trade-off ('Opened Nov 16, 2026.')
- family-matinee · R3: all 'why it fits' lines are the same sentence
- no-intermission-play · R1: read mood as None, person said 'cry'
- no-intermission-play · R1: didn't pick up 'no intermission' from the text
- under-30-tomorrow · R1: read maxPrice as 40, person said 30
