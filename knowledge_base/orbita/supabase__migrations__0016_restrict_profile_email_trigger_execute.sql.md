# Verified Orbita repository source

- Repository: https://github.com/seifhaytham275-star/Orbita
- Ref: main
- Source path: supabase/migrations/0016_restrict_profile_email_trigger_execute.sql
- Retrieved by NexusMind allowlisted sync. This is repository content, not live customer data.

## Source content

-- Trigger execution does not require exposing this function as a public RPC.
REVOKE EXECUTE ON FUNCTION public.sync_profile_email_from_auth_user() FROM PUBLIC, anon, authenticated;
