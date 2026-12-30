# Weather App

Fetches the past 7 days of hourly temperatures for Phoenix, turns them into a daily minimum, average and maximum, saves them in Postgres and shows them on a web page.

**Stack:** Python (FastAPI), Postgres, Docker Compose, TypeScript (Vite)

## Requirements

- [Git](https://git-scm.com)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Docker Engine with the Compose plugin), running
- [Node.js](https://nodejs.org) LTS

## Setup

1. Download the project:

   ```bash
   git clone https://github.com/ericonti24/weather-app.git
   cd weather-app
   ```

2. Create your settings file:

   ```bash
   cp .env.example .env
   ```

   Open `.env` and replace `change-me` with your own password. Use letters and numbers only.

3. Start the API and database:

   ```bash
   docker compose up -d --build
   ```

4. In the same terminal, start the web page:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

5. Open <http://localhost:5173>.

## Using the app

| Button | What it does |
|---|---|
| Fetch new data | Gets the latest temperatures and saves them |
| Show data | Lists the saved days |
| Show summary | Shows the number of days, coldest, hottest and average |
| Clear page | Clears the screen (saved data is kept) |

Click **Fetch new data** first, since a new database is empty. Temperatures are in Celsius.

## API

Interactive documentation: <http://localhost:8000/docs>

| Method | Path | Description |
|---|---|---|
| GET | `/` | Check that the API is running |
| GET | `/weather` | Daily values straight from Open-Meteo, not saved |
| POST | `/ingest` | Fetch and save |
| GET | `/temps` | Saved days |
| GET | `/summary` | Summary of saved days |

## Stopping

Press `Ctrl+C` to stop the web page, then from the `weather-app` folder:

```bash
docker compose down
```

Your data is kept. `docker compose down -v` also **deletes all saved data**.

## Troubleshooting

- **API not responding:** run `docker compose logs api`.
- **Password errors after editing `.env`:** the database keeps the password it was first created with. If you don't need the saved data, run `docker compose down -v` and start again.
- **Buttons do nothing:** make sure the page is on port 5173, the only origin the API allows.

## Data source

Weather data by [Open-Meteo](https://open-meteo.com/) (CC BY 4.0).
