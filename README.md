# Year Calendar

A FastAPI service that renders year-calendar wallpapers with a daily quote.

## Apple Shortcuts

1. Create a shortcut and add a **URL** action with this URL

   ```text
   https://wallpaper.tc2s.dev/v1/wallpaper.png?tz=America/Sao_Paulo&width=1290&height=2796&theme=dark
   ```

2. Add **Get Contents of URL** and leave the method as **GET**.
3. Add **Set Wallpaper Photo** and use the image returned by the previous action.
   Choose the Lock Screen or Home Screen as desired.
4. Run the shortcut once to test it. For daily updates, create a **Time of Day**
   personal automation that runs the shortcut each day.

Adjust `tz`, `width`, `height`, and `theme` (`dark` or `light`) to suit your device.

## Local development

Install Python 3.12 and the dependencies in a virtual environment.

```sh
python -m pip install -r requirements.txt
export QUOTES_URL="https://zenquotes.io/api/quotes"
uvicorn app.main:app --reload
```

The local rendering endpoint is `GET /v1/local/wallpaper`. The production
endpoint is `GET /v1/wallpaper.png` and requires an S3 bucket in `BUCKET_NAME`.

```sh
curl -o wallpaper.png 'http://127.0.0.1:8000/v1/local/wallpaper?tz=America/Sao_Paulo&width=1290&height=2796&theme=dark'
```

## Deployment

The AWS deployment uses SAM, Lambda, HTTP API and a private S3 cache.
Pushes to `main` deploy through GitHub Actions using OIDC.

See [deployment setup](docs/deployment.md) for the one-time configuration.

## Tests

```sh
python -m unittest discover -s tests -v
```

The bundled EB Garamond fonts are licensed under the
[SIL Open Font License](assets/fonts/OFL.txt).
