dealradar-ai/
├── AGENTS.md
├── .gitignore
├── README.md
├── tasks/
│   ├── todo.md
│   └── lessons.md
├── docs/
│   ├── prd.md
│   ├── build_log.md
│   ├── database_schema.md
│   ├── ebay_search.md
│   ├── telegram_notifications.md
│   ├── scheduler.md
│   └── llm_query_parser.md
└── backend/
    ├── .env.example
    ├── requirements.txt
    ├── db/
    │   └── migrations/
    │       ├── 0001_initial_schema.sql
    │       └── 0002_add_watchlist_parsed_filters.sql
    └── app/
        ├── main.py
        ├── db/
        │   └── base.py
        ├── models/
        │   ├── user.py
        │   ├── watchlist.py
        │   ├── listing_seen.py
        │   └── alert_sent.py
        ├── schemas/
        │   ├── ebay.py
        │   ├── llm_parser.py
        │   ├── notification.py
        │   ├── scheduler.py
        │   └── watchlist.py
        ├── services/
        │   ├── alert_registry.py
        │   ├── ebay_client.py
        │   ├── ebay_filters.py
        │   ├── ebay_normalizer.py
        │   ├── listing_scoring.py
        │   ├── listing_state_store.py
        │   ├── llm_parser.py
        │   ├── llm_prompts.py
        │   ├── scheduler.py
        │   ├── telegram_notifications.py
        │   ├── watchlist_processor.py
        │   ├── watchlist_search_inputs.py
        │   └── watchlist_store.py
        ├── api/
        │   ├── deps.py
        │   ├── router.py
        │   └── routes/
        │       ├── ebay.py
        │       ├── llm.py
        │       ├── notifications.py
        │       ├── scheduler.py
        │       ├── watchlist.py
        │       └── health.py
        └── core/
            ├── config.py
            └── logging.py
