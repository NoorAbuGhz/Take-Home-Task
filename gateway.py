import os
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse, FileResponse

VLLM_URL = os.environ.get("VLLM_URL", "http://vllm:8000")
VLLM_KEY = os.environ["VLLM_KEY"]
GATEWAY_KEY = os.environ["GATEWAY_KEY"]

app = FastAPI()
client = httpx.Client(timeout=httpx.Timeout(10, read=None))


def error(status, message, code):
    return JSONResponse({"error": {"message": message, "type": code, "code": code}}, status)


def allowed(request):
    key = request.headers.get("authorization", "").replace("Bearer ", "")
    return key == GATEWAY_KEY


@app.get("/")
def index():
    return FileResponse("index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/v1/models")
def models(request: Request):
    if not allowed(request):
        return error(401, "Invalid key", "invalid__key")
    return {"object": "list", "data": [{"id": "mesh-small", "object": "model"}]}


@app.post("/v1/chat/completions")
def chat(request: Request, body: dict):
    if not allowed(request):
        return error(401, "Invalid key", "invalid_key")
    if body.get("model") != "mesh-small":
        return error(404, "Model not found", "model_not_found")

    headers = {"Authorization": "Bearer " + VLLM_KEY}
    req = client.build_request("POST", VLLM_URL + "/v1/chat/completions", json=body, headers=headers)
    try:
        r = client.send(req, stream=True)
    except httpx.RequestError:
        return error(502, "Model server unavailable", "upstream_unavailable")

    if r.status_code == 200 and body.get("stream"):
        return StreamingResponse(r.iter_raw(), media_type="text/event-stream")
    return Response(r.read(), status_code=r.status_code, media_type="application/json")