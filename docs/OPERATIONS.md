# Vinaval AI deployment and maintenance

This Docker Compose deployment serves React through Nginx and proxies `/api/*` to FastAPI on the internal Docker network. Only the web port is published. FastAPI persists account/progress SQLite data and writable content in a named `app_state` volume; reviewed seed JSONL is mounted read-only and merged into runtime content at startup. TF-IDF vectors are rebuilt in memory on startup in standalone mode. The optional `vinaval` backend requires integration with the linked app's vector-store module and provider-specific credentials. This is a single-host pilot deployment, not a managed or highly available production platform.

## First deployment

1. Install Docker Engine and the Docker Compose plugin on a Linux host.
2. Clone the repository. Review the sample content and source accuracy.
3. Create deployment configuration and a strong signing secret:

   ```sh
   cp .env.example .env
   python -c 'import secrets; print(secrets.token_urlsafe(48))'
   ```

   Set the generated value as `VINAVAL_JWT_SECRET` in `.env`; configure `VINAVAL_ADMIN_EMAILS` to the email address that should receive admin tools. Do not use the example value.
4. Start and verify:

   ```sh
   docker compose config
   docker compose up -d --build
   docker compose ps
   curl -fsS http://localhost:${VINAVAL_PORT:-8080}/api/v1/health
   ```

5. Provision the admin account interactively; configured admin emails are blocked from public registration:

   ```sh
   docker compose exec api python scripts/create_admin.py
   ```

6. For public access, put a TLS-enabled reverse proxy/load balancer in front of the web port. Do not publish backend port 8000. Restrict host firewall ingress to the proxy and configure HTTPS before sharing the app.

## Update and rollback

```sh
git pull --ff-only
docker compose build --pull
docker compose up -d --remove-orphans
docker compose ps
```

Check `/api/v1/health`, then test registration/login, a known-answer and no-match query, progress, and (with an admin account) content upload. Seed changes are merged into the persistent content by chunk ID on startup; user-uploaded chunks remain unless their IDs collide. If a release fails, check out the previous revision and run `docker compose up -d --build`. Preserve the secret and named volume during rollback.

## Content maintenance

- Write original, reviewed summaries; do not copy textbook passages. Track source edition and subject-expert review in the change record.
- Keep each `chunk_id` stable. IDs must be unique; collection names must use lowercase `{exam}_{subject}_{lang}`.
- Validate seed changes with `cd backend && python scripts/seed_ncert.py`.
- In the separate full Vinaval AI app, the optional `python scripts/seed_ncert.py --upsert` writes validated chunks through its vector-store adapter. Review collection counts before/after.
- Admin uploads append validated content to the runtime content store and invalidate the retrieval cache. Test added topics and source chunks after upload.
- Test both English and Tamil, including no-match behavior, after each content release. Check source IDs/topics and not only the displayed answer.

## Accounts and student data

Passwords are stored as PBKDF2 hashes; authenticated tokens are signed with `VINAVAL_JWT_SECRET`. The first account whose email is listed in `VINAVAL_ADMIN_EMAILS` receives admin upload rights. Progress stores user ID, exam/subject/language, question text, topic, grounded status, and timestamp in SQLite. Disclose this collection to users and restrict access to the state volume. There is no self-service account deletion, password reset, or token revocation endpoint yet; do not onboard real students until a privacy policy and data-retention/deletion process are in place.

## Monitoring and incident checks

```sh
docker compose ps
docker compose logs --tail=200 api web
curl -fsS http://localhost:${VINAVAL_PORT:-8080}/api/v1/health
```

Container health checks are not alerting. Monitor host disk, memory, CPU, container health, HTTP 5xx, API latency, registration/login failures, upload errors, and no-match rates. No external telemetry or alerting is configured in this repository.

## Backup and recovery

Seed data is tracked in git. Back up the runtime state volume regularly because it contains student account data, progress, and admin-added chunks. Restrict backup access and encrypt backups at rest. Example export:

```sh
mkdir -p backups
docker compose exec -T api sh -c 'tar czf - -C /app/state .' > "backups/state-$(date -u +%Y%m%dT%H%M%SZ).tar.gz"
```

Also preserve the repository revision and store `.env`/the signing secret in a secret manager (never commit it). Restore by stopping the stack, restoring the state archive into the `app_state` volume, restoring the matching revision/config, and starting Compose. If the separate full app uses Chroma/Pinecone, back up that external store independently using its provider's documented process.

## Limits before broad public production

- This is a pilot setup, not a cloud deployment; no provider, domain, TLS certificate, alerting, or autoscaling target is configured.
- Retrieval is local TF-IDF cosine similarity over a small sample seed, not semantic embedding search; the 50 chunks are not full NCERT coverage.
- Add rate limiting, email verification, password reset, token revocation, account deletion/data export, stronger admin audit logs, formal privacy/retention policies, and a security review before broad launch.
- Plan a managed database and scalable retrieval index before multi-instance deployment. SQLite, a JSONL content store, in-memory vector construction, and one API worker are intentional single-host limitations.
