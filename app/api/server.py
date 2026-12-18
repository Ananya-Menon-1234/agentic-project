import asyncio
import os

from dotenv import load_dotenv

load_dotenv()

import gradio as gr
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app.api.main import demo, get_graph


class AskRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    thread_id: str = "default-user"


class AskResponse(BaseModel):
    health_report: str = ""
    finance_report: str = ""
    productivity_report: str = ""
    insight: str = ""
    action_decision: str = "none"
    action_taken: str = "none"


def require_api_key(x_api_key: str = Header(default="")):
    expected = os.environ.get("API_KEY", "")
    if not expected or x_api_key != expected:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


app = FastAPI(title="Personal Insight Agent API")


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

#decorator extends the behaviour of classes/functions. To the app fast api object, extends the behaviour of ask function and the endpoint handler is "/ask"
@app.post("/ask", response_model=AskResponse, dependencies=[Depends(require_api_key)]) # need the api key from environment variable to run this
async def ask(req: AskRequest): #request must be passed defined by this pydantic class only
    config = {
        "configurable": {"thread_id": req.thread_id}, #from the request thread id is taken and passed.
        "run_name": "insight-query-api",
        "tags": ["api"],
    } 
    try:
        #ainvoke means asynchronous invoke
        result = await asyncio.wait_for(
            get_graph().ainvoke({"query": req.query}, config=config), timeout=90 #take query from request and pass it while invoking the graph object.Wait for 90 seconds, within 90secs also no response then raise HTTP Exception.
        )
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="The agent pipeline timed out")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Agent pipeline failed: {e}")

    #response must be returned in this pydantic class response format
    return AskResponse(
        health_report=result.get("health_report", ""),
        finance_report=result.get("finance_report", ""),
        productivity_report=result.get("productivity_report", ""),
        insight=result.get("insight", ""),
        action_decision=result.get("action_decision", "none"),
        action_taken=result.get("action_taken", "none"),
    )


# attach gradio frontent to fast api application
#when i call dockerfile.web, i call the fast api application server only. I create demo object in gradio server in main.py but I don't actually launch it, because my dockerfile.web references server.py and not main.py.So gradio page is mounted on fast api application and fast api application server runs.
app = gr.mount_gradio_app(app, demo, path="/")