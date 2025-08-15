
FROM python:3.13-slim@sha256:f2fdaec50160418e0c2867ba3e254755edd067171725886d5d303fd7057bbf81
WORKDIR /app
COPY pyproject.toml /app/
RUN pip install .
COPY src /app/src
EXPOSE 8043
CMD ["uvicorn", "src.__main__:app", "--host", "0.0.0.0", "--port", "8043"]
