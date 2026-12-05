# Orbita plan entitlements — repository migration evidence

Sources:
- https://github.com/seifhaytham275-star/Orbita/blob/main/supabase/migrations/0025_finalize_plan_entitlements.sql
- https://github.com/seifhaytham275-star/Orbita/blob/main/supabase/migrations/0024_plan_agent_studio_features.sql

The latest entitlement finalization migration inspected is 0025_finalize_plan_entitlements.sql. It assigns:

- Free: Insight and Ledger; exports disabled; Studio disabled; provider metadata "local".
- Pro: Insight, Ledger, Stock; exports enabled; Studio disabled; provider metadata "local".
- Max: Insight, Ledger, Stock, Pulse, Reach, Echo, Studio; exports enabled; Studio enabled; provider metadata "openrouter"; standard model tier.
- Business: all Max agents plus Chatbot; exports enabled; Studio enabled; provider metadata "openrouter"; premium model tier; chatbot_assistant, astro_voice, and priority_support flags enabled.

Migration 0024 also sets plan agent features, but 0025 is later and explicitly finalizes the plan entitlements. Use 0025 when answering the current entitlement matrix, and mention source version/date uncertainty if a later migration changes it.

These are plan-level feature definitions in source code. They do not verify any individual customer's active plan, billing, or access status.
