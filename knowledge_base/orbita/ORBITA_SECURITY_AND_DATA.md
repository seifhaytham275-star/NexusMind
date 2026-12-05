# Orbita security and data boundaries

Sources:
- https://github.com/seifhaytham275-star/Orbita/blob/main/README.md
- https://github.com/seifhaytham275-star/Orbita/blob/main/supabase/migrations/0001_orbita_core.sql
- https://github.com/seifhaytham275-star/Orbita/blob/main/supabase/migrations/0026_user_owned_openrouter_keys.sql

Orbita uses Supabase Auth and PostgreSQL Row Level Security. The core schema includes profiles, organizations, memberships, invoices, payment submissions, and audit logs. The core migration defines tenant membership helpers and policies that scope access to the signed-in user and organization.

The repository's migration 0026 defines a user_ai_provider_keys table with RLS policies that limit rows to the owning authenticated user. However, the current settings route says customer-supplied provider keys are no longer accepted and returns HTTP 410 for POST/DELETE. A migration's existence must not be mistaken for a currently enabled product flow.

NexusMind must not copy customer tables, user records, invoices, bookings, payment details, credentials, or service-role secrets into its shared RAG corpus. The sync script is allowlisted to repository documentation, source code, and SQL migrations. Live Orbita customer data remains inaccessible until a dedicated connector is implemented with user authentication, organization membership validation, and tenant scoping on every request.

Do not ask the user to paste API keys, Supabase secrets, or passwords into chat. Store runtime secrets in deployment secret settings, never in Git.
