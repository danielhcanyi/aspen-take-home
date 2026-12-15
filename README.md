# Visit bill app (Flask + SQLite)

Single-container Flask app. The sqlite file lives at `./data/app.db` on the host (gitignored) and is mounted into the container at `/data`. Tables are created if missing every time the app starts.

## Run
```bash
./run.sh            # builds the image, starts the container at http://localhost:8000
docker logs -f visit-app
docker rm -f visit-app   # stop
```

## AI Use Disclosure
Prompts and searches found in `docs/ai_disclosure/`.
I had built the entire project through vibe-coding and spent the whole time researching and writing the specs.

## Billing logic
The high-level logic is found in `docs/bill_logic.md` and the fuller specs are found in my prompts 04 and 05 in `docs/ai_disclosure/claude_sonnet_5_5_agent/`
## Test
```bash
./run_tests.sh      # builds the image and runs `pytest -q` inside the container
```

## Develop
- Bill logic: replace `compute_bill()` in `app/bill.py` (currently returns a dummy bill; the detail template renders its returned shape).
- Routes: `app/routes.py`; templates: `app/templates/`; schema: `schema.sql`.
- Without Docker: `python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && DATABASE_PATH=./data/app.db flask --app wsgi run --debug` (and `pytest`).
- Dropdown values are snake_case; dates are `YYYY-MM-DD`.
- `schema.sql` uses `CREATE TABLE IF NOT EXISTS`, so schema changes to existing tables need a manual migration or deleting `data/app.db`.

## Free online deployment
The app is a plain Dockerfile with a sqlite file, so pick a host that gives a free container/web service *and* persistence:

- **Render (free web service, Docker)**: connect the GitHub repo, choose Docker runtime, set `SECRET_KEY`. Free instances sleep when idle and have an ephemeral disk, so sqlite data is lost on redeploy/restart (persistent disks are paid).
- **Fly.io**: `fly launch` (uses the Dockerfile), create a small volume (`fly volumes create data`), mount it at `/data`. Has a small free allowance but may need a card on file.
- **PythonAnywhere (free tier)**: runs Flask (no Docker) with a persistent disk, which suits sqlite; set `DATABASE_PATH` to a path in your home directory.

For a demo, Render's free tier is the quickest; for data that must persist for free, PythonAnywhere is the safest. Set `SECRET_KEY` in production, and note there is no authentication — don't store real patient data on a public instance.
