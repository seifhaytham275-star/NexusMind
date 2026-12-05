# NexusMind knowledge base

The orbita/ directory contains source-grounded summaries of the public Orbita repository. Each document records source paths and the inspected repository ref.

Refresh from the public repository:

    python scripts/sync_orbita.py --ref main

The sync script allowlists documentation, selected AI/API source files, package metadata, and SQL migrations. It excludes environment files, secrets, user exports, and customer data. Set GITHUB_TOKEN only as a deployment secret if GitHub API rate limits require it.

Orbita RAG answers must cite source paths. Repository knowledge is not live account state. NexusMind must refuse to invent order, booking, invoice, payment, subscription, or customer details.
