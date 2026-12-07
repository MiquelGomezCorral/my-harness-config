# Amazon

Amazon blocks AI agents and scrapers, so do not try to fetch it directly. Two engines cover it:

- `amazon`: a keyword search, like typing in Amazon's search box. One search.
- `amazon_product`: one product page by ASIN (the 10-character id in `/dp/<ASIN>`). One search each.

For choosing what to buy, follow `product-research.md` and use this file for the calls. `serpapi.py` is the script `calling.md` describes.

## Contents
- Defaults
- Search (`amazon`)
- Product page (`amazon_product`)
- Where to look in a product response
- Traps
- Full reviews
- Call plans

## Defaults

- **Marketplace:** `amazon_domain=amazon.es` unless the user names another. Supported domains: https://serpapi.com/amazon-domains
- **Language:** `language=es_ES`. On amazon.es, `en_GB` and `pt_PT` also work and return translated listings.
- **Query words:** in the marketplace's language. Listings on amazon.es are written in Spanish, so "auriculares inalámbricos" finds more than "wireless headphones".
- **Links for the user:** `link_clean`, or build `https://www.amazon.es/dp/<ASIN>`.

## Search (`amazon`)

| Parameter | Use |
|---|---|
| `k` | The query. Required unless browsing by `node`. |
| `amazon_domain` | Marketplace. Defaults to amazon.com, so always set it. |
| `language` | Locale, such as `es_ES`. |
| `s` | Sort: `relevanceblender` (default), `price-asc-rank`, `price-desc-rank`, `review-rank`, `date-desc-rank`, `exact-aware-popularity-rank`. |
| `rh` | Filters, as codes taken from a previous response's `filters` block. |
| `node` | Browse a category id instead of a query. Cannot be combined with `k`. |
| `page` | Results page, from 1. Each page is a search. |
| `delivery_zip` | Show what ships to a postal code. Only if the user gives one. |
| `dc` | `true` stops Amazon auto-correcting the spelling of the query. |

Use JSON here, trimmed, because the next step needs the `asin` values and Markdown drops the filter codes:

```bash
serpapi.py search engine=amazon k="monitor 27 pulgadas 1440p 144hz" amazon_domain=amazon.es language=es_ES \
  json_restrictor='organic_results[].{asin,title,brand,extracted_price,extracted_old_price,rating,reviews,bought_last_month,sponsored,prime,delivery,link_clean},filters,serpapi_pagination'
```

What each result field tells you:

| Field | Reading it |
|---|---|
| `asin` | The id for the product lookup. |
| `extracted_price`, `extracted_old_price` | Numbers, ready to compare. A missing price usually means several sellers or out of stock. |
| `rating`, `reviews` | Read them together. The count matters as much as the score. |
| `bought_last_month` | Real demand, when present. |
| `sponsored` | `true` means the seller paid for the position. Not a quality signal. |
| `prime`, `delivery` | Shipping speed and cost. |
| `badges` | "Amazon's Choice" and the like. Marketing labels, weak evidence. |

Filtering:

- **By price:** do it yourself on `extracted_price`. No extra search.
- **By anything else** (brand, free shipping, feature): try query words first. If that fails, take the `rh` code from the `filters` block and run a second search with it. Copy the codes from the response. Do not construct them.
- **Sorting by `review-rank`** surfaces well-rated items but also old ones. Check the model is current.

## Product page (`amazon_product`)

| Parameter | Use |
|---|---|
| `asin` | Required. |
| `amazon_domain` | Same marketplace as the search. An ASIN can be missing or different on another marketplace. |
| `language` | Same as the search. |
| `other_sellers` | Include offers from other sellers. |
| `delivery_zip` | As above. |

Markdown is the right format here, since you are reading, not extracting ids:

```bash
serpapi.py search engine=amazon_product asin=B0XXXXXXXX amazon_domain=amazon.es language=es_ES output=md
```

If the Markdown is too long, switch to JSON with
`json_restrictor=product_results,about_item,product_details,reviews_information,purchase_options`.

## Where to look in a product response

| Section | What is there |
|---|---|
| `product_results` | Title, brand, price, old price and discount, rating and review count, stock, delivery, `variants` and `variant_combinations`, `offers`. |
| `about_item` | The seller's bullet points. Claims, not measurements. |
| `product_details` | The spec table: dimensions, weight, model number, best-sellers rank. Some listings also carry `item_specifications`. Match these against your criteria. |
| `reviews_information.summary` | `text` (overall summary), `insights[]` (what buyers say per topic, with example snippets), `customer_reviews` (count per star). |
| `reviews_information.authors_reviews[]` | A handful of individual reviews with `title` and `text`. |
| `purchase_options` | Who sells and ships it, returns, and subscribe-and-save pricing. |
| `bought_together`, `related_products` | Accessories and alternatives. Useful when the shortlist is thin. |

Reading order: `product_details` for specs, `product_results` for the price of the right variant, the star spread in `customer_reviews`, the negative `insights`, then the seller.

## Traps

- **Variants share a listing.** The price and specs shown belong to one size or colour. Check `variants` so you compare the same configuration across products.
- **Merged listings.** Reviews may describe an older or different product. If the snippets mention another model, discount the rating.
- **Thin ratings.** 4.8 from 30 reviews says less than 4.4 from 3,000.
- **"Was" prices.** `old_price` is whatever the seller set. Do not report the discount as a saving without another source.
- **The seller.** For expensive items, "sold and shipped by Amazon" against a marketplace seller changes warranty and returns. Say which it is.
- **Only a sample of reviews.** The product page gives a summary and a few reviews, not the full set, and SerpApi's list had no separate Amazon reviews engine when this was written. For depth, add an independent review through normal search, or read the full list as "Full reviews" below describes.
- **Old models.** Amazon keeps selling previous generations at current-looking prices. Check the model number against the maker's current range.
- **Specs in the title.** Sellers stuff titles with keywords the product does not meet. Confirm must-haves in `product_details`.

## Full reviews

A product page shows five or six reviews, through SerpApi or in a browser that is not signed in. The full list at `https://www.amazon.es/product-reviews/<ASIN>/`, with its star filter and its pages, sends anyone who is not signed in to Amazon's sign-in page. On 7 December 2026 every reviews URL, the "see more reviews" button and the star rows all did.

Go further only when the choice depends on it, such as durability complaints about the one or two finalists:

1. **Try a signed-in session first.** Hand the reviews URL to the browser helper (`computer-controller`), in the browser profile kept for this: `${XDG_CACHE_HOME:-$HOME/.cache}/computer-controller/profiles/amazon-reviews`. If the reviews load, read them.
2. **If it lands on the sign-in page, ask the user to sign in** in that window, and continue when they say it is done. The profile keeps the session for later tasks. Never type a credential yourself, and never use or copy the user's own browser profile.
3. **Read little, and only read.** A few pages for the finalists, at a person's pace: `?filterByStar=critical` for the 1 to 3 star reviews, `pageNumber=2` for the next page. No cart, vote or report clicks. Do not solve a captcha: report it.
4. **Take the text, not screenshots:**
   `JSON.stringify([...document.querySelectorAll('[data-hook="review"]')].map(r => r.innerText.replace(/\s+/g, ' ').trim()))`

The sign-in wall and the text extraction were tried; reading while signed in had not been when this was written. Amazon's terms forbid automated collection and the session is the user's own account, so this never becomes bulk scraping.

## Call plans

| Job | Calls | Searches |
|---|---|---|
| "Best X for Y" | 1 search + 3 to 5 product pages | 4 to 6 |
| "A or B?" with ASINs or links given | 2 product pages | 2 |
| "A or B?" by name | 1 search per product to find the ASIN (or find the ASIN with normal search for free) + 2 pages | 2 to 4 |
| "How much is X right now?" | 1 product page if the ASIN is known, otherwise 1 search | 1 |
| "What do buyers complain about?" | 1 product page, then normal search for independent reviews, then "Full reviews" if that is not enough | 1 |

Normal search engines often show an Amazon product's URL in their results. If you can get the ASIN from there, the search step is free.

## Docs

- Search: https://serpapi.com/amazon-search-api.md
- Product: https://serpapi.com/amazon-product-api.md
- Languages per marketplace: https://serpapi.com/amazon-languages
