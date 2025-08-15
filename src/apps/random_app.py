from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import secrets


random_app = FastAPI(
    title='Random Utility',
    description='Endpoints for generating random values.',
    version='0.1.0',
)


class RandomIntRequest(BaseModel):
    """Request body for generating a random integer in an inclusive range."""
    start: int = Field(..., description='Inclusive lower bound of the range.')
    stop: int = Field(..., description='Inclusive upper bound of the range (must be >= start).')


class RandomIntResponse(BaseModel):
    """Represents a randomly generated integer within a closed interval [start, stop]."""
    value: int = Field(..., description='The generated random integer value (inclusive range).')


@random_app.post(
    '/',
    response_model=RandomIntResponse,
    summary='Get random integer in inclusive range',
    tags=['utility'],
)
async def get_random_int(body: RandomIntRequest) -> RandomIntResponse:
    """Generate a cryptographically secure random integer within [start, stop].

    Send JSON: {"start": 1, "stop": 10}
    Uses Python's 'secrets' module for stronger randomness suitable for scenarios where
    predictability is undesirable.
    """
    start = body.start
    stop = body.stop
    if stop < start:
        raise HTTPException(status_code=400, detail="'stop' must be greater than or equal to 'start'.")
    # secrets.randbelow returns [0, n), so adjust to inclusive range.
    value = start + secrets.randbelow(stop - start + 1)
    return RandomIntResponse(value=value)
