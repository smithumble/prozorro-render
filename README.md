# Prozorro Render API

## Setup (local)

### Run application
```
python -m render.api
```
or
```
gunicorn catalog.api:application --bind 0.0.0.0:8000 --worker-class aiohttp.GunicornWebWorker
```
