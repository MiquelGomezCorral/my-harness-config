# Calling SerpApi

`serpapi.py` below is `python3 <skill>/serpapi/scripts/serpapi.py`, where `<skill>` is the `web-search` skill folder.

## Contents
- The script
- Checking the quota
- Choosing the output format
- Trimming a JSON response
- Finding an engine's parameters
- Errors

## The script

```bash
serpapi.py account
serpapi.py search engine=google_light q="query" gl=es hl=es
serpapi.py search engine=amazon k="query" amazon_domain=amazon.es output=md
```

- **Parameters:** `search` takes any SerpApi parameter as `name=value`. Quote a value that has spaces. `engine` is required, because SerpApi would otherwise run a Google search and spend one.
- **The key:** the script reads it from `${XDG_CONFIG_HOME:-$HOME/.config}/serpapi/api_key` and removes it from everything it prints. Never read that file, print the key, or pass `api_key` yourself.
- **No key:** the script says so and exits. Tell the user in one line and continue with normal search. The user saves the key themselves. Never ask them to paste it into the chat.
- **Output:** the result goes to stdout, JSON unless you ask for Markdown. An error goes to stderr with a non-zero exit, so run `set -o pipefail` before piping into `jq` or `head`. Without it a failed call looks like an empty result.
- **Blocked network:** some sandboxes block outbound requests to serpapi.com. If the script says SerpApi is unreachable, do not retry it another way. Report it.

## Checking the quota

```bash
serpapi.py account
```

It is free, and the script drops the key and the account's email from the answer. Read `total_searches_left`, `this_month_usage` and `this_hour_searches`. The plan's limits are `searches_per_month` and `account_rate_limit_per_hour`.

## Choosing the output format

- **Markdown (`output=md`): for reading.** It is roughly half the tokens of JSON. It drops filter sections, nested details and internal ids, so use it when you only need to read and summarize, such as a product page.
- **JSON: when a later step needs a value.** Ids, filter codes, pagination tokens and exact numeric fields live here: an Amazon `asin`, a filter's `rh`, a Maps `data_id`. Trim it with `json_restrictor`.

Pick one format per search. Asking for the same search in both formats may count twice.

## Trimming a JSON response

`json_restrictor` keeps only the parts you name. Works on every engine.

| Want | Value |
|---|---|
| One section | `organic_results` |
| First three items | `organic_results[0:3]` |
| One field of every item | `organic_results[].title` |
| Several fields of every item | `organic_results[].{title,link,snippet}` |
| Several sections | `organic_results[].{title,link},related_searches` |

Put the value in single quotes, since the shell would expand the braces: `json_restrictor='organic_results[].{title,link}'`.

The script adds `error` to the list for you. Without it a failed search would look like an empty one.

## Finding an engine's parameters

In this order:

1. The reference file beside this one, if the engine is covered.
2. The API's doc page as markdown: `https://serpapi.com/<api-page>.md`. Find the page name in https://serpapi.com/llms.txt.

Read before calling. A wrong parameter name may not raise an error. If it is ignored, the search succeeds with the wrong result and the quota is spent.

For Google engines, results depend on country and language. Set `gl` (country, such as `es`), `hl` (language) and, for local results, `location` (a city string).

## Errors

Failed searches are not billed.

| The script prints | What to do |
|---|---|
| `No SerpApi key` | Tell the user the key is missing and continue with normal search. |
| `HTTP 401`, invalid key | Stop. Tell the user the key is wrong. Do not retry. |
| `HTTP 400`, missing parameter | Read the engine's parameters, fix the call, retry once. |
| `HTTP 429`, rate limit or quota reached | Stop using SerpApi for this task. Tell the user and continue with normal search. |
| `HTTP 200` with a "no results" message | Change the query or the engine once. If it is still empty, report it. |
| `SerpApi unreachable` | The sandbox or the network blocks the host. Report it. |
