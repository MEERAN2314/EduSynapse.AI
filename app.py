# --- Environment Variables ---
from dotenv import load_dotenv
load_dotenv()

# --- Imports ---
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse # Remove RedirectResponse import
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from pydantic import BaseModel
from typing import Optional # Import Optional
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from passlib.context import CryptContext # Import for password hashing
import logging # Import logging module

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Define a dummy tool for now to resolve NameError
@tool
def get_current_weather(location: str) -> str:
    """Returns the current weather in a given location."""
    return f"The weather in {location} is sunny with 25 degrees Celsius."

tools = [get_current_weather]

# --- App Initialization ---
app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/assets", StaticFiles(directory="assets"), name="assets")
# Connect to MongoDB
mongo_uri = os.getenv("MONGO_URI")
mongo_db_name = os.getenv("MONGO_DB_NAME")

client = MongoClient(mongo_uri)
db = client[mongo_db_name]
agents_collection = db['agents']
counters_collection = db['counters'] # New collection for auto-incrementing IDs
users_collection = db['users'] # New collection for users
chat_history_collection = db['chat_history'] # New collection for chat history

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Function to get next sequence value for agent_id
def get_next_sequence(name):
    ret = counters_collection.find_one_and_update(
        {"_id": name},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True
    )
    return ret["seq"]

# Function to get next sequence value for chat_id
def get_next_chat_sequence(name):
    ret = counters_collection.find_one_and_update(
        {"_id": name},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True
    )
    return ret["seq"]

# --- Environment Variables ---
load_dotenv()
google_api_key = os.getenv("GEMINI_API_KEY")
groq_api_key = os.getenv("GROQ_API_KEY")

# --- Model Management ---
available_models = {
    "gemini-2.0-flash": {
        "class": ChatGoogleGenerativeAI,
        "params": {
            "model": "gemini-2.0-flash",
            "temperature": 0.7,
            "google_api_key": google_api_key
        }
    },
    "gemma-7b-it": {
        "class": ChatGroq,
        "params": {
            "groq_api_key": groq_api_key,
            "model": "gemma-7b-it"
        }
    },
    "llama3-70b-8192": {
        "class": ChatGroq,
        "params": {
            "groq_api_key": groq_api_key,
            "model": "llama3-70b-8192"
        }
    },
    "llama3-8b-8192": {
        "class": ChatGroq,
        "params": {
            "groq_api_key": groq_api_key,
            "model": "llama3-8b-8192"
        }
    },
}

def create_llm(model_name: str):
    logging.info(f"Attempting to create LLM for model: {model_name}")
    if model_name in available_models:
        model_data = available_models[model_name]
        try:
            llm_instance = model_data["class"](**model_data["params"])
            logging.info(f"Successfully created LLM instance for {model_name}")
            return llm_instance
        except Exception as e:
            logging.error(f"Error creating LLM instance for {model_name}: {e}", exc_info=True)
            raise ValueError(f"Failed to create LLM for '{model_name}'. Check API key and model parameters.") from e
    else:
        logging.error(f"Model '{model_name}' not found in available_models.")
        raise ValueError(f"Model '{model_name}' not found.")

# --- Agent/Personality Management ---
current_agent_name = "Default Agent"

# --- Prompt Templates ---
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an AI assistant. Your personality is: {personality}. When answering questions, please provide detailed and informative responses. If you are unsure of the answer, please say so."),
    ("human", "{text}")
])


# --- Pydantic Models ---
class ChatInput(BaseModel):
    text: str
    model_name: str = "gemini-2.0-flash"
    chat_id: Optional[int] = None # Add chat_id for history
    username: str # Add username

class ChatSessionInput(BaseModel):
    chat_id: Optional[int] = None
    title: Optional[str] = "New Chat"
    username: str # Add username

class AgentSaveInput(BaseModel):
    agent_name: str
    personality: str
    model_name: str = "gemini-2.0-flash" # Default model
    agent_id: Optional[int] = None # Add agent_id as optional for updates

class SelectAgentInput(BaseModel):
    agent_name: str

class SignupInput(BaseModel):
    username: str
    email: str
    password: str

class LoginInput(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    message: str
    username: Optional[str] = None

class ChatTitleUpdateInput(BaseModel):
    username: str
    title: str

# --- Agent Routes ---
@app.post("/agents", response_model=dict)
async def create_agent(item: AgentSaveInput):
    """Create a new agent/personality and select it."""
    global current_agent_name
    agent_id = get_next_sequence("agentid") # Get auto-incrementing ID
    agent_data = {
        "agent_id": agent_id,
        "name": item.agent_name,
        "personality": item.personality,
        "model_name": item.model_name
    }
    agents_collection.insert_one(agent_data)
    current_agent_name = item.agent_name
    return {"message": f"Agent '{item.agent_name}' created and selected", "current_agent": current_agent_name}

@app.put("/agents/{agent_id}", response_model=dict)
async def update_agent(agent_id: int, item: AgentSaveInput):
    """Update an existing agent's details."""
    global current_agent_name
    updated_data = {
        "name": item.agent_name,
        "personality": item.personality,
        "model_name": item.model_name
    }
    result = agents_collection.update_one({"agent_id": agent_id}, {"$set": updated_data})
    if result.matched_count:
        # If the name was changed, update current_agent_name if it was the one being edited
        # This logic might need adjustment if current_agent_name is based on agent_id
        return {"message": f"Agent '{item.agent_name}' updated successfully", "current_agent": current_agent_name}
    return {"message": "Agent not found", "current_agent": current_agent_name}

@app.delete("/agents/{agent_id}", response_model=dict)
async def delete_agent(agent_id: int):
    """Delete a specific agent."""
    result = agents_collection.delete_one({"agent_id": agent_id})
    if result.deleted_count:
        return {"message": "Agent deleted successfully"}
    return {"message": "Agent not found"}

@app.get("/agents", response_model=dict)
async def get_agents():
    """Get all saved agents and the current one."""
    global current_agent_name
    agents_data = list(agents_collection.find())
    # Convert ObjectId to string for JSON serialization
    for agent in agents_data:
        agent['_id'] = str(agent['_id'])
        agent['agent_id'] = str(agent['agent_id']) # Convert agent_id to string
    return {"agents": agents_data, "current_agent": current_agent_name}

@app.post("/agents/select", response_model=dict)
async def select_agent(item: SelectAgentInput):
    """Select an agent by name."""
    global current_agent_name
    agent_data = agents_collection.find_one({"name": item.agent_name})
    if agent_data:
        current_agent_name = item.agent_name
        # No need to update saved_agents here as it's removed
        return {"message": f"Agent '{current_agent_name}' selected", "current_agent": current_agent_name}
    return {"message": "Agent not found", "current_agent": current_agent_name}

@app.get("/agents/{agent_id}", response_model=dict)
async def get_agent_details(agent_id: int):
    """Get details of a specific agent by ID."""
    agent_data = agents_collection.find_one({"agent_id": agent_id})
    if agent_data:
        # Convert ObjectId to string for JSON serialization
        agent_data['_id'] = str(agent_data['_id'])
        return agent_data
    return {"message": "Agent not found"}

@app.post("/signup", response_model=dict)
async def signup_user(user: SignupInput):
    """Register a new user."""
    # Check if username or email already exists
    if users_collection.find_one({"username": user.username}):
        return {"message": "Username already registered"}
    if users_collection.find_one({"email": user.email}):
        return {"message": "Email already registered"}

    hashed_password = pwd_context.hash(user.password)
    user_data = {
        "username": user.username,
        "email": user.email,
        "hashed_password": hashed_password
    }
    users_collection.insert_one(user_data)
    return {"message": "User registered successfully"}

@app.post("/login", response_model=LoginResponse)
async def login_user(user: LoginInput):
    """Authenticate a user."""
    user_in_db = users_collection.find_one({"username": user.username})
    if not user_in_db:
        return {"message": "Incorrect username or password", "username": None}

    if not pwd_context.verify(user.password, user_in_db["hashed_password"]):
        return {"message": "Incorrect username or password", "username": None}

    return {"message": "Login successful", "username": user.username}

# --- Model Routes ---
@app.get("/models", response_model=dict)
async def get_models():
    """Get available model names."""
    global available_models
    return {"models": list(available_models.keys())}

# --- Chat Route ---
@app.post("/chat", response_model=dict)
async def chat_with_agent(item: ChatInput):
    """Chat with the selected agent using the specified model and save to chat history."""
    global current_agent_name
    agent_data = agents_collection.find_one({"name": current_agent_name})
    if not agent_data:
        personality_to_use = "You are a helpful assistant. Please format your responses using Markdown for clarity and structure."
        model_to_use = item.model_name
    else:
        personality_to_use = agent_data.get("personality", "You are a helpful assistant. Please format your responses using Markdown for clarity and structure.")
        model_to_use = agent_data.get("model_name", item.model_name)

    chat_id = item.chat_id
    if chat_id is None:
        chat_id = get_next_chat_sequence("chatid")
        # Create a new chat session entry if it's a new chat
        chat_history_collection.insert_one({
            "chat_id": chat_id,
            "username": item.username, # Store username
            "title": item.text, # Set title to the first message
            "messages": []
        })

    try:
        logging.info(f"Creating LLM for chat with model: {model_to_use}")
        llm = create_llm(model_to_use)
        user_message = {"sender": "user", "text": item.text, "timestamp": os.getenv("CURRENT_TIME")}
        chat_history_collection.update_one(
            {"chat_id": chat_id, "username": item.username}, # Filter by username
            {"$push": {"messages": user_message}}
        )

        if any(word in item.text.lower() for word in ["weather", "temperature", "forecast"]):
            logging.info(f"Tool-calling agent triggered for weather query: {item.text} using model: {model_to_use}")
            agent_prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a helpful weather assistant. Your personality is: {personality}. Use the provided tools to answer questions about the weather."),
                ("human", "{text}"),
                ("placeholder", "{agent_scratchpad}")
            ])
            agent = create_tool_calling_agent(llm, tools, agent_prompt)
            agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
            result = await agent_executor.ainvoke({"text": item.text, "personality": personality_to_use})
            response_text = result.get('output', 'I am unable to process this weather request.')
            logging.info(f"Tool-calling agent response: {response_text}")
        else:
            logging.info(f"Standard LLM chain triggered for query: {item.text} using model: {model_to_use}")
            chat_chain = LLMChain(llm=llm, prompt=prompt)
            result = await chat_chain.ainvoke({"text": item.text, "personality": personality_to_use})
            response_text = result.get('text', 'I am unable to process this request.')
            logging.info(f"Standard LLM chain response: {response_text}")

        ai_message = {"sender": "ai", "text": response_text, "timestamp": os.getenv("CURRENT_TIME")}
        chat_history_collection.update_one(
            {"chat_id": chat_id, "username": item.username}, # Filter by username
            {"$push": {"messages": ai_message}}
        )
        return {"response": response_text, "chat_id": chat_id}
    except Exception as e:
        logging.error(f"Error in chat_with_agent: {e}", exc_info=True) # Log full traceback
        return {"response": f"An error occurred. Please check the server logs.", "chat_id": chat_id}

@app.post("/chat/new", response_model=dict)
async def create_new_chat_session(item: ChatSessionInput):
    """Create a new chat session."""
    chat_id = get_next_chat_sequence("chatid")
    chat_history_collection.insert_one({
        "chat_id": chat_id,
        "username": item.username, # Store username
        "title": item.title if item.title else "New Chat",
        "messages": []
    })
    return {"message": "New chat session created", "chat_id": chat_id}

@app.get("/chat/sessions", response_model=dict)
async def get_chat_sessions(username: str): # Accept username as query parameter
    """Get all chat sessions for a specific user."""
    sessions = list(chat_history_collection.find({"username": username}, {"_id": 0, "chat_id": 1, "title": 1}))
    return {"sessions": sessions}

@app.get("/chat/history/{chat_id}", response_model=dict)
async def get_chat_history(chat_id: int, username: str): # Accept username as query parameter
    """Get chat history for a specific session and user."""
    chat_session = chat_history_collection.find_one({"chat_id": chat_id, "username": username}, {"_id": 0}) # Filter by username
    if chat_session:
        return {"chat_history": chat_session["messages"], "title": chat_session.get("title", "New Chat")}
    return {"message": "Chat session not found", "chat_history": []}

@app.put("/chat/update_title/{chat_id}", response_model=dict)
async def update_chat_title(chat_id: int, item: ChatTitleUpdateInput):
    """Update the title of a specific chat session."""
    result = chat_history_collection.update_one(
        {"chat_id": chat_id, "username": item.username},
        {"$set": {"title": item.title}}
    )
    if result.matched_count:
        return {"message": "Chat title updated successfully"}
    return {"message": "Chat session not found or unauthorized"}

@app.delete("/chat/{chat_id}", response_model=dict)
async def delete_chat_session(chat_id: int, username: str):
    """Delete a specific chat session."""
    result = chat_history_collection.delete_one({"chat_id": chat_id, "username": username})
    if result.deleted_count:
        return {"message": "Chat session deleted successfully"}
    return {"message": "Chat session not found or unauthorized"}

# --- Root Route ---
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/agents-overview", response_class=HTMLResponse)
async def agents_overview(request: Request):
    agents_data = await get_agents()
    return templates.TemplateResponse("agents_overview.html", {"request": request, "agents": agents_data["agents"]})

@app.get("/agent-configuration", response_class=HTMLResponse)
async def agent_configuration_page(
    request: Request,
    agent_id: Optional[int] = None,
    agent_name: Optional[str] = None,
    personality: Optional[str] = None,
    model_name: Optional[str] = None
):
    context = {"request": request}
    if agent_id is not None:
        context["agent_id"] = agent_id
        context["agent_name"] = agent_name
        context["personality"] = personality
        context["model_name"] = model_name
    return templates.TemplateResponse("agent_configuration.html", context)

@app.get("/chat", response_class=HTMLResponse)
async def chat_page(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

# --- Main Entrypoint ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8001)
