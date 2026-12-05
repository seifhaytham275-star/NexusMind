# Security notes

- Provider credentials belong in server-side environment variables only. Never commit `.env`.
- Set a strong unique `APP_SECRET` and `APP_ENV=production` for a production deployment.
- Use HTTPS and a trusted reverse proxy; configure host restrictions before public exposure.
- Keep uploaded documents private and avoid uploading secrets or customer personal information.
- The initial deployment is intended for a single trusted operator or small private instance. Add rate limiting, email verification, password reset, backups, and a managed database before offering public multi-tenant access.
- Orbita Core answers only from Markdown sources explicitly added to `knowledge_base/`. Live account operations are intentionally not simulated.
