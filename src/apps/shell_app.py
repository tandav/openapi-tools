import subprocess

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


shell_app = FastAPI(
    title='Shell Execution Utility',
    description='Execute simple system commands (non-interactive) and return their output.',
    version='0.1.0',
)


class ShellCommandRequest(BaseModel):
    """Request body specifying a command to execute via explicit argument list.

    Only `args` is accepted (list of strings) representing the argv vector:
    [executable, arg1, ...]. This avoids ambiguous shell parsing & injection.
    """

    args: list[str] = Field(..., min_items=1, description='Argument vector: [program, arg1, ...].')
    timeout: float = Field(10.0, gt=0, description='Timeout in seconds before the process is aborted.')


class ShellCommandResponse(BaseModel):
    returncode: int | None = Field(None, description='Process return code (None if timed out).')
    stdout: str = Field('', description='Captured standard output (truncated if large).')
    stderr: str = Field('', description='Captured standard error (truncated if large).')
    timed_out: bool = Field(False, description='True if the command exceeded the timeout.')


MAX_OUTPUT_CHARS = 32_000  # prevent excessively large payloads


@shell_app.post('/', response_model=ShellCommandResponse, summary='Execute a system command', tags=['utility'])
async def execute_command(body: ShellCommandRequest) -> ShellCommandResponse:  # noqa: S603 (validated usage)
    """Run a system command and capture its output.

    Safety considerations:
    - Does NOT use shell=True (avoids shell injection); arguments are passed directly.
    - Output truncated to MAX_OUTPUT_CHARS characters per stream.
    """
    args = body.args
    if not args:
        raise HTTPException(status_code=400, detail='No executable specified.')

    try:
        completed = subprocess.run(  # noqa: S603
            args,
            capture_output=True,
            text=True,
            timeout=body.timeout,
            check=False,
        )
        stdout = (completed.stdout or '')[:MAX_OUTPUT_CHARS]
        stderr = (completed.stderr or '')[:MAX_OUTPUT_CHARS]
        return ShellCommandResponse(
            returncode=completed.returncode,
            stdout=stdout,
            stderr=stderr,
            timed_out=False,
        )
    except subprocess.TimeoutExpired as e:
        return ShellCommandResponse(
            returncode=None,
            stdout=(e.stdout or '')[:MAX_OUTPUT_CHARS] if hasattr(e, 'stdout') else '',
            stderr=(e.stderr or '')[:MAX_OUTPUT_CHARS] if hasattr(e, 'stderr') else 'Timed out',
            timed_out=True,
        )
    except FileNotFoundError:
        raise HTTPException(status_code=400, detail=f'Executable not found: {args[0]!r}')
