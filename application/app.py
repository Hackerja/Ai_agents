from fastapi import FastAPI
import asyncio
from ai.agent import orchestrate

from contextlib import asynccontextmanager

orchestrator = orchestrate()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await orchestrator.setup()
    yield


app = FastAPI(lifespan=lifespan)

@app.get("/home")
async def home( query: str, thread_id: str):
     response = await orchestrator.ask(query, thread_id)
     return response

@app.post('/resume')
async def resume(permmsion:str, thread_id:str):
     print('resuming')
     respone = await orchestrator.resume(permmsion=permmsion, thread_id=thread_id)
     return respone

     

    

	
