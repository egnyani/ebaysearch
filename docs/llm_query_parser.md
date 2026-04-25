# LLM Query Parser

DealRadar AI uses the LLM only to parse natural-language watchlist input into structured filters. It does not execute searches, deduplicate listings, schedule jobs, or make alert decisions.

## Configuration

Required for live parsing:

- `DEEPINFRA_API_KEY` for the current DeepInfra-backed setup
- `OPENAI_API_KEY` or `LLM_API_KEY` only when `LLM_PROVIDER=openai`

The parser auto-selects `deepinfra` when `DEEPINFRA_API_KEY` is present and no OpenAI key is configured. `LLM_PROVIDER` can be set explicitly to `deepinfra` or `openai`.

Generic env names such as `api_key` are not used for live LLM calls unless they look like an OpenAI key. This prevents unrelated provider keys from being sent to the wrong provider.

Optional:

- `LLM_MODEL`, provider-specific override
- DeepInfra default model: `deepseek-ai/DeepSeek-V3`
- OpenAI default model: `gpt-4o-mini`
- `LLM_REQUEST_TIMEOUT_SECONDS`, default `20`

Secrets are loaded through backend config and are not logged.

## Provider Calls

- DeepInfra uses the OpenAI-compatible chat completions endpoint at `https://api.deepinfra.com/v1/openai/chat/completions`
- OpenAI uses the Responses API endpoint at `https://api.openai.com/v1/responses`

The provider response is parsed separately from backend validation. Markdown fences or surrounding text are stripped only to extract a JSON object, then Pydantic validation rejects unsupported fields.

## API

```text
POST /llm/parse-watchlist
```

Request:

```json
{
  "raw_query": "omega watch under 500"
}
```

Response:

```json
{
  "filters": {
    "raw_query": "omega watch under 500",
    "keyword": "omega watch",
    "category": null,
    "max_price": "500.00",
    "condition": null,
    "seller_rating_min": "98.00",
    "min_feedback_count": 100,
    "marketplace": "EBAY_US",
    "item_location_preference": "US_ONLY",
    "allow_import_charges": false,
    "buying_options": ["FIXED_PRICE"],
    "sort_preference": "best_match"
  },
  "raw_llm_response": {},
  "used_backend_defaults": []
}
```

## Supported Fields

- `raw_query`
- `keyword`
- `category`
- `max_price`
- `condition`
- `seller_rating_min`
- `min_feedback_count`
- `marketplace`
- `item_location_preference`
- `allow_import_charges`
- `buying_options`
- `sort_preference`

Unsupported filters are rejected by validation rather than silently accepted.

## Defaults

Backend defaults are applied after the raw LLM response is validated:

- marketplace defaults to `EBAY_US`
- item location defaults to `US_ONLY`
- seller rating defaults to `98.00`
- feedback count defaults to `100`
- import charges default to disallowed
- buying options default to `FIXED_PRICE`
- sort preference defaults to `best_match`

## Failure Behavior

- Missing LLM key returns `503`
- Provider API failure returns `502`
- Invalid or unsupported LLM output returns `422`

The parser fails closed: invalid output is not converted into a watchlist.
