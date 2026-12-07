# Product research: criteria first, products second

Use this for any "find me the best X", "which X should I buy" or "compare these" request, on any store. Then read the store's own file (for Amazon, `amazon.md`) for the calls.

The order matters. Searching a store before you know what makes one product better than another gives you a list ranked by the store's advertising. Work out the criteria first, and the search becomes a filter.

## Contents
1. Read the request
2. Learn the category
3. Ask the user (only what changes the shortlist)
4. Turn criteria into a search
5. Shortlist
6. Read each candidate
7. Cross-check outside the store
8. Present
- When to skip steps
- Call budget

## 1. Read the request

Write down what you already know: the product, any model named, budget, constraints, and how they will use it. Check the conversation and anything you remember about the user before treating something as unknown.

## 2. Learn the category

Use normal search for this. It is free, and buying guides are not behind walls.

Find one or two recent buying guides or lab-test sites for the category, and from them build:

- **The 4 to 7 criteria that separate good from bad** in this category. For each: what it means in plain words, what counts as good enough, and who needs it.
- **The noise:** specs that sellers push but that do not change the experience.
- **The dealbreakers:** compatibility and fit (size, connector, voltage, standard).
- **The price tiers:** what each step up in price buys.

Do this fresh for each category and each time. Product generations change, and last year's threshold may be this year's baseline.

Example for a TV, to show the shape (not a list to reuse):

| Matters | Why | Who needs it |
|---|---|---|
| Panel type (OLED, Mini-LED, LED) | Sets contrast and black level | Dark-room film watchers gain most from OLED |
| Peak brightness | Decides how it looks in a bright room and with HDR | Bright living rooms |
| Size against viewing distance | Too small is the most common regret | Everyone |
| 120 Hz with HDMI 2.1 | Smooth motion for consoles and sport | Gamers. Others can ignore it |
| Smart system and update support | Apps keep working for years | Anyone not using an external box |

Noise for a TV: "dynamic contrast" figures, branded motion numbers, 8K, an "HDR" label with no brightness behind it.

## 3. Ask the user (only what changes the shortlist)

People cannot state a preference about a feature they do not understand. So explain the trade-off in a line, then ask about their life, not about specs.

**Ask**, in one batch of at most four questions:
- **Budget ceiling**, if not given.
- **Hard constraints** you cannot guess: the space it must fit, what it must connect to.
- **Main use**, phrased so the answer maps to your criteria: "Mostly films at night, daytime TV in a bright room, or console gaming?"
- **One real trade-off** from step 2, in plain words: "For the same money you can have a bigger screen or deeper blacks. Which matters more?"

Give each question a sensible default so the user can answer "defaults are fine".

**Do not ask:**
- anything already said, or already known about the user
- spec questions ("Do you need VRR?"). Translate them into use ("Do you play on a console?")
- anything whose answer would not change which products make the list
- brand, colour or other taste questions, unless the user raised them
- open-ended "any other preferences?"
- permission to start searching

## 4. Turn criteria into a search

- **Must-haves** go into the query words and the store's filters.
- **Budget** becomes a price cut on the results.
- **Nice-to-haves** stay out of the query. Use them later for ranking, because over-specific queries hide good products whose titles lack the keyword.
- **Query language** matches the store's country.

## 5. Shortlist

One store search, then pick 3 to 5 candidates from the results page using signals that are already there:

- inside the budget and meeting every must-have visible in the title
- a rating backed by volume: hundreds of reviews beat a perfect score from twenty
- a recognisable brand or seller
- not there only because it is sponsored

Drop anything failing a dealbreaker. If fewer than three survive, loosen one nice-to-have before spending another search.

## 6. Read each candidate

One product lookup per candidate. Look, in this order:

1. **Specs against your criteria.** Fill a row per product. Write "not stated" where the page is silent. A missing spec is information.
2. **Which variant the price belongs to.** Size, colour and capacity share one listing. Compare like with like.
3. **The review summary and the star spread.** A high average with a fat 1-star tail means a quality-control lottery.
4. **Recurring complaints.** One angry review is noise. The same failure in several is a finding. Check the complaints are about this model, since listings get merged.
5. **Seller, delivery and returns.**
6. **The "was" price.** Treat discount claims as decoration.

## 7. Cross-check outside the store

Back to normal search, for the top one or two only:

- an independent review or lab test of that exact model
- the model's release year, to catch old stock sold as new
- optionally, the price elsewhere (one `google_shopping_light` search)

If the independent verdict contradicts the store reviews, say so and trust the test.

## 8. Present

Lead with the answer.

```
**Pick: <product>** at <price> (<store>, <date>). One sentence on why it fits what they said.

| | Pick | Alternative 1 | Alternative 2 |
|---|---|---|---|
| <criterion 1> | | | |
| <criterion 2> | | | |
| Price | | | |
| Main drawback | | | |

- **Cheaper option:** <product>, and what you give up.
- **Not verified:** <anything you could not confirm>.

Links to each product page.
```

- Compare on the user's criteria only, not every spec on the page.
- Rank by fit to their answers, not by star rating.
- Give every product its main drawback. A comparison with no downsides is an advert.

## When to skip steps

- **"Just pick one" or nobody to ask:** skip step 3. State the assumptions you made at the top of the answer.
- **Models already named ("A or B?"):** skip steps 4 and 5. Still do step 2, briefly, so you know what to compare.
- **A cheap, simple item:** shrink step 2 to a minute and ask nothing unless a dealbreaker is unknown.

## Call budget

| Step | SerpApi searches |
|---|---|
| Learn the category, ask, cross-check | 0 (normal search) |
| Store search | 1 |
| Candidates | 3 to 5 |
| Optional second search or price check | 0 to 2 |
| **Total** | **4 to 8** |
