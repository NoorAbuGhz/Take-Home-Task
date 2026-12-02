# Take-Home Task

A FastAPI gateway in front of vLLM. The gateway is the only published port (8080). It checks the caller's key, then calls vLLM with a separate private key. It also serves a chat page at `/`.

## Files

```
docker-compose.yaml   runs vLLM and the gateway
Dockerfile            builds the gateway image
gateway.py            the gateway
index.html            chat page
fake_vllm.py          fake model server for testing
requirements.txt      Python packages
.env                  keys (not committed)
```

## Keys

Create `.env`:

```
VLLM_KEY=vllm-key
GATEWAY_KEY=gateway-key
```

Use `GATEWAY_KEY` in the chat page. `VLLM_KEY` is private to the gateway and vLLM.

## Docker error

vLLM (CPU) failed to start on my machine:

I did not have enough memory available to Docker to run vLLM, even after adjusting its settings. Instead, I tested the gateway, key checks and chat page against a fake model server that returns a fixed streamed reply.

## Run with the fake model server

```
pip install -r requirements.txt
uvicorn fake_vllm:app --port 9999
```

In a second terminal:

```
$env:VLLM_KEY="secret-key"
$env:GATEWAY_KEY="gateway-key"
$env:VLLM_URL="http://localhost:9999"
uvicorn gateway:app --port 8080
```

Open http://localhost:8080 and use `gateway-key`.

## Run with Docker Compose

```
docker compose up --build
```

Wait for `docker compose ps` to show vLLM as `healthy`, then open http://localhost:8080 and use your `GATEWAY_KEY` with your input. 
