import json
import time
from fastapi import FastAPI, Header
from fastapi.responses import StreamingResponse

app = FastAPI()


@app.post("/v1/chat/completions")
def chat(body: dict, authorization: str = Header(None)):
    # show which key the gateway sent upstream (should be VLLM_KEY)
    print("upstream received:", authorization)

    def gen():
        # send the reply one word at a time, like a real model
        for word in "This is a fake vllm response.".split():
            chunk = {"object": "chat.completion.chunk", "model": "mesh-small",
                     "choices": [{"index": 0, "delta": {"content": word + " "}, "finish_reason": None}]}
            yield f"data: {json.dumps(chunk)}\n\n"
            time.sleep(0.3)
        yield "data: [DONE]\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream")