from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import asyncio
from credit_card_workflow import run_workflow, WorkflowInput

# Load environment variables
load_dotenv()

# Set OpenAI API key from environment
openai_api_key = os.getenv('OPEN_AI_API_KEY')
if openai_api_key:
    os.environ['OPENAI_API_KEY'] = openai_api_key

app = FastAPI()

# CORS middleware to allow frontend to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    question: str
    credit_cards: List[str]
    credit_card_info: Optional[List[dict]] = []

@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        # Create WorkflowInput with user's question and credit cards
        workflow_input = WorkflowInput(
            input_as_text=request.question,
            credit_cards=request.credit_cards,
            credit_card_info=request.credit_card_info or []
        )
        
        # Run the workflow
        result = await run_workflow(workflow_input)
        
        return {
            "success": True,
            "response": result["output_text"]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.get("/api/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

