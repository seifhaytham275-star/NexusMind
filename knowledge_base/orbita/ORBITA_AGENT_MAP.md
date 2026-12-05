# Orbita Astro specialist agent map

Source: https://github.com/seifhaytham275-star/Orbita/blob/main/src/app/api/astro/route.ts

The Astro routing map in the inspected source defines:
- Ledger: invoices, accounting, payments, and expenses.
- Echo: customers, customer service, orders, and communications.
- Pulse: appointments, bookings, reminders, and scheduling.
- Stock: products, inventory, quantities, and stock movements.
- Reach: marketing, advertising, campaigns, and content.
- Insight: analytics, reports, summaries, and general business questions.
- Studio: post, reel, and story creative briefs.
- Chatbot: Business plan conversational assistant.

The source route describes organization context containing organization ID, name, industry, membership role, and plan code. It checks active/trial subscription state and access end date before accepting Astro access. Sensitive actions require owner/manager authorization and are returned as requiring approval rather than executed immediately.

This is a code-level routing/feature map, not proof that every integration or action is active in production. The repository README explicitly lists several integrations as not active. No NexusMind live customer data connector is configured by this knowledge corpus.
