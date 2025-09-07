from fastapi import FastAPI
import os
import clickhouse_connect

app = FastAPI(title="CrisisPulse API", version="1.0.0")

def get_ch_client():
    return clickhouse_connect.get_client(
        host=os.environ["CLICKHOUSE_HOST"],
        port=int(os.environ.get("CLICKHOUSE_PORT", "8123")),
        username=os.environ["CLICKHOUSE_USER"],
        password=os.environ["CLICKHOUSE_PASSWORD"],
        database=os.environ["CLICKHOUSE_DB"],
    )

@app.get("/health")
def healthcheck():
    try:
        client = get_ch_client()
        client.command("SELECT 1")
        return {"status": "ok", "clickhouse": True}
    except Exception as e:
        return {"status": "error", "detail": str(e)}

@app.get("/stats")
def stats():
    client = get_ch_client()
    result = client.query("SELECT source, count() AS events FROM incidents GROUP BY source ORDER BY events DESC")
    return {"stats": result.result_rows}