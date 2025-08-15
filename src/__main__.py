from fastapi import FastAPI

from src.apps.random_app import random_app
from src.apps.shell_app import shell_app


app = FastAPI(
    title='OpenAPI Tools Root',
    description='Root application exposing sub-app utilities mounted at /random and /shell.',
    version='0.2.0',
)

# Mount sub-applications so they each have isolated OpenAPI docs at /<mount>/docs
app.mount('/random', random_app)
app.mount('/shell', shell_app)


@app.get('/health', summary='Health check', tags=['meta'])
async def health():
    """Lightweight health check endpoint returning service status."""
    return {'status': 'ok'}

