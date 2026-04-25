# PRD | DealRadar AI

## Product Name
DealRadar AI

## Problem
Users miss good eBay deals because manual searching is repetitive, inconsistent, and easy to forget.

## Goal
Let users save product searches, monitor eBay every hour, and receive Telegram alerts only when strong deals appear.

## Users
Primary user:
- individual shopper using the tool personally

## Core Use Case
A user enters a search like:
"Omega watch under 500 from trusted sellers"

The system:
1. parses the request
2. saves structured search criteria
3. checks eBay every 60 minutes
4. filters for trusted sellers
5. scores candidate listings
6. sends a Telegram alert only when a meaningful match appears

Current MVP alerting behavior:
- parser output is saved with the watchlist so scheduled runs do not reparse every cycle
- backend rules exclude non-US/import-fee listings unless filters explicitly allow them
- candidate listings are scored from price fit, seller trust, feedback count, shipping, and auction support
- duplicate alerts are suppressed unless a lower price or meaningfully stronger listing appears

## Functional Requirements

### Watchlist
User can:
- add a watch item
- edit a watch item
- delete a watch item
- pause or resume a watch item
- view last checked time
- view last alert status

### Query Parsing
The system should accept natural language input.
The LLM should convert it into structured filters.

Example output:
```json
{
  "keyword": "omega watch",
  "category": "watches",
  "max_price": 500,
  "seller_rating_min": 98,
  "min_feedback_count": 100,
  "condition": ["new", "used"]
}
