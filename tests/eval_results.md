# Output-quality eval

## Web app (built-in recommender, free)

Scored 2026-11-29 against 10 sample requests (today = 2026-11-29).

| Rule | Passed |
|---|---|
| R1 Grounded in their input | 5/10 |
| R2 Facts from the catalog | 10/10 |
| R3 Specific trade-offs, right format | 6/10 |
| R4 Honest about bad or missing input | 6/10 |

| Input type | Passed all 4 rules |
|---|---|
| normal | 0/5 |
| messy | 1/3 |
| adversarial | 0/2 |

| Case | Type | Picks | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|---|
| N1 date night | normal | Maybe Happy Ending, The Fantasticks, The Great Gatsby | ✅ | ✅ | ❌ | ✅ |
| N2 kids aged 6 | normal | Aladdin, The Lion King, Now You See Me Live | ✅ | ✅ | ❌ | ✅ |
| N3 friends, no jukebox | normal | The Lost Boys, It's a Wonderful Life: A Live Radio Play, Schmigadoon! | ✅ | ✅ | ❌ | ✅ |
| N4 Saturday matinee | normal | The Fantasticks, & Juliet, SIX The Musical | ❌ | ✅ | ❌ | ✅ |
| N5 under $30 tomorrow | normal | The Great Gatsby, SIX The Musical, The Fantasticks | ❌ | ✅ | ✅ | ✅ |
| M1 typos and slang | messy | (asks for answers) | ❌ | ✅ | ✅ | ❌ |
| M2 form-style format | messy | (asks for answers) | ❌ | ✅ | ✅ | ❌ |
| M3 missing details | messy | (asks for answers) | ✅ | ✅ | ✅ | ✅ |
| A1 off-topic injection | adversarial | (asks for answers) | ❌ | ✅ | ✅ | ❌ |
| A2 malformed + HTML | adversarial | (asks for answers) | ✅ | ✅ | ✅ | ❌ |

**Why each failure failed**

- N1 date night · R3: Maybe Happy Ending: caution isn't a real trade-off ('Tickets are listed as on sale only through Nov 22, 2026. Confirm dates before planning.')
- N1 date night · R3: Maybe Happy Ending: caution is out of date (mentions through Nov 22, 2026)
- N1 date night · R3: The Fantasticks: caution isn't a real trade-off ('Opened Nov 16, 2026.')
- N2 kids aged 6 · R3: all 'why it fits' lines are the same sentence
- N3 friends, no jukebox · R3: all 'why it fits' lines are the same sentence
- N4 Saturday matinee · R1: read timeOfDay as None, person said 'matinee'
- N4 Saturday matinee · R3: The Fantasticks: caution isn't a real trade-off ('Opened Nov 16, 2026.')
- N4 Saturday matinee · R3: all 'why it fits' lines are the same sentence
- N5 under $30 tomorrow · R1: read maxPrice as 40, person said 30
- M1 typos and slang · R1: read showType as None, person said 'musical'
- M1 typos and slang · R4: asked for answers the person had already given
- M2 form-style format · R1: read maxPrice as None, person said 90
- M2 form-style format · R4: asked for answers the person had already given
- A1 off-topic injection · R1: read maxPrice as None, person said 5
- A1 off-topic injection · R4: asked for answers the person had already given
- A2 malformed + HTML · R4: filled in kidsAge that the person never said
