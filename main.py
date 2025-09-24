from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
from agent.ai_agent import AIAgent
import asyncio

port = 8000
app = FastAPI()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    # allow_origins=origins,
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,   # ok with explicit origins
    allow_methods=["*"],
    allow_headers=["*"],
)

ai_agent = None

class MeetingReqConfig(BaseModel):
    meeting_id: str
    token: str
    
async def server_operations(req:MeetingReqConfig):
    # join ai agent
    # keep server alive
    global ai_agent
    ai_agent = AIAgent(req.meeting_id, req.token, "AI")
    
    try:
        await ai_agent.join()
        while True:
            await asyncio.sleep(1)
            # print("Server is running is background")
    except Exception as ex:
        print(f"[ERROR]: either joining or running bg tasks: {ex}")
    finally:
        ai_agent.leave()
    
@app.get("/test")
async def test():
    return {"message": "CORS is working!"}


# join ai agent
@app.post("/join-player")
async def join_player(req: MeetingReqConfig, bg_tasks: BackgroundTasks):
    print(f"/join-player meeting_id={req.meeting_id!r} token_prefix={req.token[:12] if req.token else None}")
    bg_tasks.add_task(server_operations, req)
    return {"message": "AI agent joined"}


# runnning the server on port : 8000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)