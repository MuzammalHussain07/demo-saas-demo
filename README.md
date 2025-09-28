# demo_saas - Minimal Django + Stripe + Docker demo

This repo is a *minimal* demo that shows a Django app with:
- Stripe Checkout (subscription mode, test keys)
- Webhook endpoint (basic)
- Dockerfile + docker-compose
- GitHub Actions CI (basic check)
- Simple templates and admin enabled

## Quick steps to run locally (without Docker) - 10 minutes

1. Unzip the archive and `cd` into the folder:
   ```bash
   unzip demo_saas_demo.zip
   cd demo_saas_demo
   ```

2. Create a Python virtualenv and activate it:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` (or export env vars). A sample `.env.example` is included.
   Set at least:
   - `DJANGO_SECRET_KEY`
   - `STRIPE_SECRET_KEY` (test)
   - `STRIPE_PUBLISHABLE_KEY` (test)
   - `STRIPE_PRICE_ID` (create a price in Stripe test dashboard)

5. Run migrations and create a superuser:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. Start the dev server:
   ```bash
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/`

7. To test Stripe checkout:
   - Use Stripe test API keys.
   - Create a Product & Price in Stripe (Recurring) and set `STRIPE_PRICE_ID` to the price ID.
   - Click the Subscribe button on the home page (will redirect to Stripe test Checkout).

8. To test webhooks locally, use the Stripe CLI to forward events:
   ```bash
   stripe listen --forward-to localhost:8000/webhook/
   ```

## Run with Docker (recommended imitation of production)

1. Copy `.env.example` to `.env` and fill values.
2. Build and start containers:
   ```bash
   docker-compose up --build
   ```
3. Migrate & create superuser (in another shell):
   ```bash
   docker-compose exec web python manage.py migrate
   docker-compose exec web python manage.py createsuperuser
   ```
4. App will be at `http://localhost:8000`

## Deploying to Hetzner (short checklist)
- Push code to GitHub.
- Use GitHub Actions or build a Docker image and push to a registry.
- Spin up a small Hetzner VM (e.g. cx31) and install Docker + docker-compose.
- Copy `.env` to the server, `docker-compose up -d --build`.
- Add Nginx/Traefik on the host for TLS (Let's Encrypt) and reverse proxy to container.
- Use Hetzner Object Storage for user-uploaded files, and Postgres on a dedicated VM or managed DB.
- Set up backups: dump Postgres daily to Object Storage and keep lifecycle per your policy.

## Notes
- This is a demo — do not use the default SECRET_KEY or DEBUG=True in production.
- For production: enable HTTPS, HSTS, secure headers, use managed Postgres or dedicated DB server, and use object storage for large files.
