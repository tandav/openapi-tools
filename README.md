# openapi-tools

FastAPI service exposing small, composable utilities behind OpenAPI endpoints that you can wire into OpenWebUI (or any OpenAI/OpenAPI tools client).

It mounts two sub-apps under a single root service:
- /random — generate secure random integers
- /shell — run non-interactive system commands by explicit argv (no shell parsing)

Root also provides a health check at /health. Each sub-app has its own interactive docs at /<mount>/docs.

## Quickstart (local)

You can run the API in two simple ways on Windows PowerShell.

### Option A: Using uv (recommended)
- Requires Python 3.13+ and uv installed.

```
# Start the dev server (auto-reload) on port 8000
uv run uvicorn src.__main__:app --reload

# Open docs
# Root docs show only metadata; sub-app docs are here:
#   http://127.0.0.1:8000/random/docs
#   http://127.0.0.1:8000/shell/docs
```

### Option B: Using a virtualenv + pip

```
# Create and activate venv
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install runtime deps
pip install fastapi uvicorn pydantic httpx

# Run the server
python -m uvicorn src.__main__:app --reload
```

## Docker

Build and run locally:

```
docker build -t openapi-tools:local .
docker run --rm -p 8043:8043 openapi-tools:local

# Docs
#   http://127.0.0.1:8043/random/docs
#   http://127.0.0.1:8043/shell/docs
```

Compose example (uses an image tag; change to your own if building locally):

```yaml
services:
	openapi-tools:
		image: registry.tandav.me/selfhosted/openapi-tools
		pull_policy: always
		restart: unless-stopped
		container_name: openapi-tools
		ports:
			- "8043:8043"
```

## API overview

- Root
	- GET /health — returns {"status":"ok"}
	- Docs: http://localhost:<port>/docs

- Random Utility (mounted at /random)
	- POST /random/
		- Body: { start: int, stop: int } (inclusive range, stop >= start)
		- Response: { value: int }
	- Docs: http://localhost:<port>/random/docs

- Shell Execution Utility (mounted at /shell)
	- POST /shell/
		- Body: { args: string[], timeout?: number }
			- args is the argv vector: [program, arg1, ...]
		- Response: { returncode: int|null, stdout: string, stderr: string, timed_out: boolean }
	- Docs: http://localhost:<port>/shell/docs

## Example requests (PowerShell)

- Health check

```
curl.exe -s http://127.0.0.1:8000/health
```

- Random integer between 1 and 10 (inclusive)

```
curl.exe -s -X POST "http://127.0.0.1:8000/random/" ^
	-H "Content-Type: application/json" ^
	-d '{"start":1,"stop":10}'
```

- Execute a command (prints Python version) with 5s timeout

```
curl.exe -s -X POST "http://127.0.0.1:8000/shell/" ^
	-H "Content-Type: application/json" ^
	-d '{"args":["python","--version"],"timeout":5}'
```

Notes:
- When running via Docker, replace port 8000 with 8043 in the examples above.
- In PowerShell, curl is an alias to Invoke-WebRequest; use curl.exe to ensure standard curl behavior.

## Security considerations

The /shell endpoint:
- Does NOT use shell=true and accepts explicit argv to reduce injection risk.
- Still executes arbitrary programs available in the container/host. Treat it as privileged and restrict access (network policies, auth, or disable/remove if not needed).
- Output is truncated to 32,000 chars per stream to prevent oversized responses.

## Project structure

```
src/
	__main__.py      # Root FastAPI app; mounts sub-apps at /random and /shell
	apps/
		random_app.py  # Random integer utility
		shell_app.py   # Safe-ish command execution utility (argv only, timeout)
```

## Compatibility

- Python: 3.13+
- Ports: 8000 (local dev) or 8043 (Docker image defaults)

## Integration with OpenWebUI

Point OpenWebUI Tools to the service base URL (local or Docker). Each mounted app exposes its own OpenAPI schema via the /openapi.json path under its mount, e.g. /random/openapi.json and /shell/openapi.json, which many tooling systems can auto-discover from the docs URL.

## License

Add a license file if you intend to distribute. If unsure, consider MIT or Apache-2.0.
