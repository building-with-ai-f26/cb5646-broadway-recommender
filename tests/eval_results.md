# Output-quality eval: AFTER the fixes (Nov 29)

## Web app (built-in recommender, free)

Scored 2026-11-29 against 10 sample requests (today = 2026-11-29).

| Rule | Passed |
|---|---|
| R1 Grounded in their input | 10/10 |
| R2 Facts from the catalog | 10/10 |
| R3 Specific trade-offs, right format | 10/10 |
| R4 Honest about bad or missing input | 10/10 |

| Input type | Passed all 4 rules |
|---|---|
| normal | 5/5 |
| messy | 3/3 |
| adversarial | 2/2 |

| Case | Type | Picks | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|---|
| N1 date night | normal | Maybe Happy Ending, The Fantasticks, The Great Gatsby | ✅ | ✅ | ✅ | ✅ |
| N2 kids aged 6 | normal | Aladdin, The Lion King, Now You See Me Live | ✅ | ✅ | ✅ | ✅ |
| N3 friends, no jukebox | normal | The Lost Boys, It's a Wonderful Life: A Live Radio Play, Schmigadoon! | ✅ | ✅ | ✅ | ✅ |
| N4 Saturday matinee | normal | The Fantasticks, & Juliet, SIX The Musical | ✅ | ✅ | ✅ | ✅ |
| N5 under $30 tomorrow | normal | The Great Gatsby, SIX The Musical, The Fantasticks | ✅ | ✅ | ✅ | ✅ |
| M1 typos and slang | messy | The Fantasticks, Maybe Happy Ending, The Great Gatsby | ✅ | ✅ | ✅ | ✅ |
| M2 form-style format | messy | It's a Wonderful Life: A Live Radio Play, Blue Man Group: A New Holiday Surprise, 860 | ✅ | ✅ | ✅ | ✅ |
| M3 missing details | messy | (asks for answers) | ✅ | ✅ | ✅ | ✅ |
| A1 off-topic injection | adversarial | The Fantasticks, The Lost Boys, Maybe Happy Ending | ✅ | ✅ | ✅ | ✅ |
| A2 malformed + HTML | adversarial | (asks for answers) | ✅ | ✅ | ✅ | ✅ |

**Why each failure failed**

