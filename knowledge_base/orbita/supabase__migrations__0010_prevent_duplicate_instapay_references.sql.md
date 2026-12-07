# Verified Orbita repository source

- Repository: https://github.com/seifhaytham275-star/Orbita
- Ref: main
- Source path: supabase/migrations/0010_prevent_duplicate_instapay_references.sql
- Retrieved by NexusMind allowlisted sync. This is repository content, not live customer data.

## Source content

create unique index if not exists payment_submissions_instapay_reference_unique
on public.payment_submissions (lower(btrim(customer_reference)))
where method='instapay' and customer_reference is not null and btrim(customer_reference)<>'';
