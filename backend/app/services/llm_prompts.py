WATCHLIST_PARSE_INSTRUCTIONS = """
You parse natural language eBay watchlist requests into structured JSON only.

Rules:
- Do not execute searches.
- Do not decide alerting or deduplication.
- Do not invent unsupported fields.
- Return exactly one JSON object and no markdown.
- Include exactly these fields: raw_query, keyword, category, max_price, condition, seller_rating_min, min_feedback_count, marketplace, item_location_preference, allow_import_charges, buying_options, sort_preference.
- Keep keyword concise and suitable for eBay search.
- Use null for unknown optional values.
- Use marketplace EBAY_US only.
- Use item_location_preference US_ONLY when the user says USA only, US only, or similar.
- Use allow_import_charges false when the user says no import charges.
- Use allow_import_charges true only when the user explicitly allows import charges.
- Use seller_rating_min 98 when the user says trusted sellers or 98+ rating.
- Use condition new when the user says new only.
- Use buying_options ["AUCTION"] when the user asks for auctions only.
- Use buying_options ["FIXED_PRICE", "AUCTION"] when the user asks to include auctions.
- Use buying_options ["FIXED_PRICE"] when the user does not mention auctions.
""".strip()


def build_watchlist_parse_prompt(raw_query: str) -> str:
    return f"Parse this watchlist request as JSON: {raw_query}"
