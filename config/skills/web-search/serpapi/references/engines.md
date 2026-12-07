# Which engine for which wall

Pick the engine from the need. Parameter names differ between engines, so use the ones in the table and read the docs for anything beyond them (see `calling.md`, "Finding an engine's parameters").

## Engine map

| Need | `engine` | Main inputs | Read results from |
|---|---|---|---|
| Amazon search | `amazon` | `k`, `amazon_domain` | `organic_results` (see `amazon.md`) |
| Amazon product page | `amazon_product` | `asin`, `amazon_domain` | `product_results`, `reviews_information` (see `amazon.md`) |
| Prices across shops | `google_shopping_light` | `q`, `gl`, `hl` | `shopping_results` |
| Walmart, eBay search | `walmart`, `ebay` | `query` (Walmart), `_nkw` (eBay) | `organic_results` |
| Local businesses | `google_maps` | `q`, optionally `ll` or `location` | `local_results` or `place_results` |
| Reviews of a place | `google_maps_reviews` | `data_id` (from `google_maps`) | `reviews` |
| Research papers | `google_scholar` | `q` | `organic_results` |
| Flights | `google_flights` | `departure_id`, `arrival_id`, `outbound_date`, `return_date` or `type=2` | `best_flights` |
| Hotels | `google_hotels` | `q`, `check_in_date`, `check_out_date`, `adults` | `properties` |
| Jobs | `google_jobs` | `q`, `location` | `jobs_results` |
| Stock quote | `google_finance` | `q` | `summary` |
| Search interest over time | `google_trends` | `q` | check docs |
| YouTube search | `youtube` | `search_query` | `video_results` |
| iOS apps | `apple_app_store` | `term` | `organic_results` |
| Knowledge panel, answer box | `google` | `q` | `knowledge_graph`, `answer_box` |
| General web, when normal search finds nothing | `google_light` | `q` | `organic_results` |
| News, when normal search finds nothing | `google_news_light` | `q` | `news_results` |
| Another engine's view | `bing`, `duckduckgo` | `q` | `organic_results` |

The `_light` engines are faster and return smaller responses. Prefer them when they cover the need.

## Gotchas

- **Query parameter names:** `amazon` uses `k`, `youtube` uses `search_query`, `ebay` uses `_nkw`, `walmart` uses `query`, `apple_app_store` uses `term`, `google_maps_reviews` uses `data_id`. Google engines use `q`.
- **Flights take airport codes and dates, not a text query.** One-way needs `type=2`. Round trips need `return_date`.
- **Hotels need both dates and `adults`.**
- **Never invent dates, places or party sizes.** Ask the user for the missing ones, because a search on made-up dates is a wasted search.
- **Maps returns either a list or a single place.** Check `local_results` and `place_results`.
- **Shopping prices come from resellers.** For one retailer's own price, search `google_light` with `site:retailer.com` in the query, or use that retailer's own engine.
- **Google results are local.** Set `gl` and `hl` (for example `gl=es`, `hl=es`), and `location` for anything near the user.

## Two-step lookups

Some data needs an id from a first search. Use JSON for step one, since Markdown drops ids.

- **Place reviews:** `google_maps` with the business name and city → take `data_id` → `google_maps_reviews` with that `data_id`. Two searches.
- **Amazon product details:** `amazon` search → take `asin` → `amazon_product`. See `amazon.md`.
- **More results:** follow `serpapi_pagination.next` when the response has it. Each page is a search, so page only when the first page lacked what you need.

## Also available

These exist but are not detailed here. Look up the engine name and parameters in https://serpapi.com/llms.txt before using one.

- **Stores:** Walmart product and reviews, eBay product, Best Buy, Target, Home Depot, Flipkart, TikTok Shop
- **Travel:** Booking.com, Airbnb, Expedia, Tripadvisor, Google Travel Explore
- **Places and reviews:** Yelp, Tripadvisor, OpenTable, Apple Maps, Bing Maps
- **Jobs and companies:** Indeed, Glassdoor, Upwork, Crunchbase
- **Property:** Zillow, Realtor.com
- **Video:** YouTube video details and transcripts
- **Google extras:** Lens and reverse image, Patents, Play Store, Events, Images, Videos, AI Overview, AI Mode
