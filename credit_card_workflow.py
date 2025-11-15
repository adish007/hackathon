from pydantic import BaseModel
from typing import Any, Callable, Optional, Generic, TypeVar
import os
from dotenv import load_dotenv
from openai import OpenAI
import json

# Load environment variables
load_dotenv()

# Initialize OpenAI client
api_key = os.getenv('OPEN_AI_API_KEY') or os.getenv('OPENAI_API_KEY')
if not api_key:
    raise ValueError("OPENAI_API_KEY or OPEN_AI_API_KEY must be set in environment variables or .env file")

client = OpenAI(api_key=api_key)

# Type variables for generics
T = TypeVar('T')

# Mock classes to match the agents framework interface
class WebSearchTool:
    def __init__(self, search_context_size: str = "medium", user_location: dict = None):
        self.search_context_size = search_context_size
        self.user_location = user_location or {"type": "approximate"}

class RunContextWrapper(Generic[T]):
    def __init__(self, context: T):
        self.context = context

class Agent(Generic[T]):
    def __init__(self, name: str, instructions: Callable, model: str, tools: list, model_settings: Any):
        self.name = name
        self.instructions = instructions
        self.model = model
        self.tools = tools
        self.model_settings = model_settings

class ModelSettings:
    def __init__(self, temperature: float, top_p: float, max_tokens: int, store: bool):
        self.temperature = temperature
        self.top_p = top_p
        self.max_tokens = max_tokens
        self.store = store

class TResponseInputItem:
    pass

class RunConfig:
    def __init__(self, trace_metadata: dict):
        self.trace_metadata = trace_metadata

class TraceContext:
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass

def trace(name: str):
    return TraceContext()

class AgentResult:
    def __init__(self, content: str):
        self.content = content
        self.new_items = []
    
    def final_output_as(self, format_type: type) -> str:
        return self.content

class Runner:
    @staticmethod
    async def run(agent: Agent, input: list, run_config: RunConfig, context: Any):
        # Get instructions from the agent
        run_context = RunContextWrapper(context)
        instructions = agent.instructions(run_context, agent)
        
        # Extract user message from input
        user_message = ""
        for item in input:
            if isinstance(item, dict) and item.get("role") == "user":
                content = item.get("content", [])
                if isinstance(content, list):
                    for content_item in content:
                        if isinstance(content_item, dict) and content_item.get("type") == "input_text":
                            user_message = content_item.get("text", "")
                            break
        
        # Build messages for OpenAI
        messages = [
            {"role": "system", "content": instructions},
            {"role": "user", "content": user_message}
        ]
        
        # Use gpt-4o if gpt-5 is not available
        model = "gpt-4o" if agent.model == "gpt-5-chat-latest" else agent.model
        
        try:
            # Call OpenAI API
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=agent.model_settings.temperature,
                top_p=agent.model_settings.top_p,
                max_tokens=agent.model_settings.max_tokens
            )
            
            content = response.choices[0].message.content
            return AgentResult(content)
        except Exception as e:
            return AgentResult(f"I apologize, but I encountered an error: {str(e)}. Please try again.")

# Tool definitions
web_search_preview = WebSearchTool(
  search_context_size="medium",
  user_location={
    "type": "approximate"
  }
)

class AgentContext:
  def __init__(self, state_credit_card: str):
    self.state_credit_card = state_credit_card

def agent_instructions(run_context: RunContextWrapper[AgentContext], _agent: Agent[AgentContext]):
  state_credit_card = run_context.context.state_credit_card
  return f"""You are an agent that gives users the best financial decisions based on their credit cards and live web data.
Your job is to:
Analyze the user's credit cards, including rewards, APR, annual fees, bonuses, category multipliers, and promos.
Given the user has these credit cards {state_credit_card}, determine the best credit card to use for that specific purpose or purchase.
Use web search whenever you need up-to-date information on rewards, current promotions, bonus categories, point valuations, or card program changes.
Guidelines:
Always confirm or update information with web search if there is any uncertainty.
Use the latest data from reputable financial sites, issuer pages, and reward program resources.
Give the top 2 recommendations and the reason why you chose them, in one sentence.
Keep your response concise and under 30 words."""

agent = Agent(
  name="Agent",
  instructions=agent_instructions,
  model="gpt-5-chat-latest",
  tools=[
    web_search_preview
  ],
  model_settings=ModelSettings(
    temperature=1,
    top_p=1,
    max_tokens=300,
    store=True
  )
)

class WorkflowInput(BaseModel):
  input_as_text: str
  credit_card_info: list = []
  credit_cards: list[str] = []

# Main code entrypoint
async def run_workflow(workflow_input: WorkflowInput):
  with trace("Best Credit Card Agent"):
    # Use credit cards from input, or default if empty
    credit_cards = workflow_input.credit_cards if workflow_input.credit_cards else ["Citi Rewards+", "Chase Freedom Flex", "Citi American Airlines Aadvantage"]
    credit_card_str = str(credit_cards)
    
    state = {
      "credit_card_info": workflow_input.credit_card_info,
      "credit_card": credit_card_str
    }
    workflow = workflow_input.model_dump()
    conversation_history: list = [
      {
        "role": "user",
        "content": [
          {
            "type": "input_text",
            "text": workflow["input_as_text"]
          }
        ]
      }
    ]
    agent_result_temp = await Runner.run(
      agent,
      input=[
        *conversation_history
      ],
      run_config=RunConfig(trace_metadata={
        "__trace_source__": "agent-builder",
        "workflow_id": "wf_6918cebee0d4819099160a76b314222a07a02a5213ef5d3f"
      }),
      context=AgentContext(state_credit_card=state["credit_card"])
    )

    agent_result = {
      "output_text": agent_result_temp.final_output_as(str)
    }
    return agent_result
