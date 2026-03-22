# Year Calendar API 

An API for generating year calendar wallpapers with a daily quote, optimized for iOS Shortcuts automations.

## Architecture

- **Compute**: Deployed on **Google Cloud Run** for scalable, serverless execution.
- **Storage**: Uses **Google Cloud Storage** to cache generated daily wallpapers, minimizing redundant rendering and external API calls.

## Usage

### Cloud (Production)
Returns the generated PNG image directly (or fetches it from the GCS cache).

**Endpoint:** `GET https://wallpaper.tc2s.dev/v1/wallpaper.png`

**Example:**
```bash
curl -O -J "https://wallpaper.tc2s.dev/v1/wallpaper.png?tz=America/Sao_Paulo&width=1290&height=2796&theme=dark"
```

You can use Apple Shortcuts to automate the daily download and setting of the wallpaper on your iOS device.

### Local (Development)
Generates the wallpaper and saves it directly to a local directory, completely bypassing Cloud Storage.

**Endpoint:** `GET` or `POST /v1/local/wallpaper`

**Example:**
```bash
curl "http://127.0.0.1:8000/v1/local/wallpaper?tz=America/Sao_Paulo&width=1290&height=2796&theme=dark&output_dir=output"
```

## Local Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set up environment variables:
   ```bash
   export QUOTES_URL="your-quotes-api-url (adapt quotes.py if needed - recommended to use a free quotes API like https://zenquotes.io/)"
   ```
3. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```