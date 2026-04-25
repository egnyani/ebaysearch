# Database Schema

This is the MVP schema for DealRadar AI. The source-of-truth migrations are:

`backend/db/migrations/0001_initial_schema.sql`
`backend/db/migrations/0002_add_watchlist_parsed_filters.sql`

The project targets Supabase Postgres, but the backend does not connect to a live database yet. Apply the migration only after database configuration is added.

The SQLAlchemy model definitions live in `backend/app/models/` and mirror this migration for application code.

## Design Principles

- Keep authentication simple for MVP.
- Store enough listing and alert metadata to explain alert decisions.
- Use hard database constraints for values the product depends on.
- Keep watchlist, listing, and alert records tied back to a user.
- Avoid scheduler, deduplication, and alert suppression magic outside persisted state.

## users

Purpose: stores the MVP user record without implementing full authentication.

Important fields:
- `id` uuid primary key
- `email` optional unique contact field
- `telegram_chat_id` optional unique Telegram delivery target
- `display_name` user-facing name
- `timezone` default scheduling/display timezone
- `created_at`, `updated_at`

Constraints:
- Requires at least one contact field: `email` or `telegram_chat_id`
- `email` is unique when present
- `telegram_chat_id` is unique when present

## watchlist

Purpose: stores saved deal monitoring rules.

Important fields:
- `id` uuid primary key
- `user_id` foreign key to `users.id`
- `name` user-facing rule name
- `raw_query` original user input
- `search_query` normalized eBay query
- `max_price` price ceiling
- `currency` default `USD`
- `desired_condition` optional condition filter
- `min_seller_feedback_percent` default `98.00`
- `min_seller_feedback_count` default `100`
- `parsed_filters` optional JSONB copy of validated LLM parser output
- `is_active`
- `last_checked_at`
- `created_at`, `updated_at`

Constraints:
- Deletes when the owning user is deleted
- `(user_id, name)` is unique
- Query/name fields cannot be blank
- `max_price` must be positive
- Seller feedback percent must be between 0 and 100
- Seller feedback count must be non-negative
- Condition must be one of the MVP supported values when present

## listings_seen

Purpose: records eBay listings observed for a watchlist rule.

Important fields:
- `id` uuid primary key
- `user_id` foreign key to `users.id`
- `watchlist_id` foreign key to `watchlist.id`
- `ebay_item_id`
- `title`
- `listing_url`
- `price`
- `currency`
- `condition`
- `seller_username`
- `seller_feedback_percent`
- `seller_feedback_count`
- `listing_status`
- `first_seen_at`, `last_seen_at`, `last_price_change_at`
- `created_at`, `updated_at`

Constraints:
- Deletes when the owning user or watchlist is deleted
- `(watchlist_id, ebay_item_id)` is unique
- Price must be non-negative
- Seller feedback percent must be between 0 and 100
- Seller feedback count must be non-negative
- Listing status must be `active`, `ended`, `unavailable`, or `unknown`

## alerts_sent

Purpose: records notifications that were sent, skipped, or failed.

Important fields:
- `id` uuid primary key
- `user_id` foreign key to `users.id`
- `watchlist_id` foreign key to `watchlist.id`
- `listing_seen_id` foreign key to `listings_seen.id`
- `alert_type`
- `price_at_alert`
- `currency`
- `score` optional ranking score
- `explanation` optional alert explanation
- `telegram_message_id` optional Telegram result metadata
- `delivery_status`
- `error_message`
- `sent_at`, `created_at`

Constraints:
- Deletes when the owning user, watchlist, or listing record is deleted
- Alert type must be `new_listing`, `better_price`, `stronger_listing`, or `reappeared`
- Delivery status must be `sent`, `failed`, or `skipped`
- Score must be between 0 and 100 when present
- `(watchlist_id, listing_seen_id, alert_type, price_at_alert)` is unique to reduce duplicate alert sends

## Next Schema Work

- Add Supabase connection settings when credentials are available.
- Add a migration runner or Alembic setup once database access is configured.
- Add watchlist CRUD schemas and route validation against these fields.
- Revisit user identity after the MVP Telegram flow is clearer.
