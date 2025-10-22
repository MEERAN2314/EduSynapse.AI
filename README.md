# EduSynapse.AI: AI Agent Management Platform

EduSynapse.AI is a robust platform designed for creating, managing, and interacting with AI agents. Built with FastAPI, Langchain, and integrated with various Large Language Models (LLMs) like Groq and Google Gemini, it provides a flexible environment for developing and deploying AI personalities. The platform also features user authentication, chat history management, and a dynamic web interface.

## Features

*   **FastAPI Backend**: A high-performance Python web framework for building robust APIs.
*   **Langchain Integration**: Utilizes Langchain for seamless integration and orchestration of AI models and tools.
*   **Multiple LLM Support**: Supports various LLMs including Groq (Gemma, Llama3) and Google Gemini for diverse AI capabilities.
*   **Agent Management**: Create, configure, update, and delete custom AI agents with unique personalities and assigned models.
*   **User Authentication**: Secure user signup and login functionalities.
*   **Chat History**: Persistent chat sessions with agents, including title updates and deletion.
*   **Dynamic Web UI**: A comprehensive web-based user interface for managing agents, engaging in chat, and handling user accounts.
*   **MongoDB Integration**: Stores agent configurations, user data, and chat histories.

## Technologies Used

*   **Backend**: FastAPI, Python
*   **AI Framework**: Langchain
*   **LLMs**: Groq (Gemma, Llama3), Google Gemini
*   **Database**: MongoDB
*   **Frontend**: HTML, CSS, JavaScript (Jinja2 for templating)
*   **Dependency Management**: pip

## Project Structure

```
.
├── app.py              # Main FastAPI application with all backend logic
├── templates/          # HTML templates for the web interface
│   ├── agent_builder.html
│   ├── agent_configuration.html
│   ├── agents_overview.html
│   ├── chat.html
│   ├── index.html
│   ├── login.html
│   └── signup.html
├── static/             # Static files (CSS, JavaScript, images)
│   ├── auth.js
│   └── style.css
├── assets/             # Project assets (icons, logos)
│   ├── agent-icon.png
│   └── logo.png
├── .env                # Environment variables (e.g., API keys, MongoDB URI)
├── README.md           # Project documentation
└── requirements.txt    # Python dependencies
```

## Setup Instructions

Follow these steps to set up and run the EduSynapse.AI application locally.

### 1. Clone the Repository

```bash
git clone https://github.com/MEERAN2314/EduSynapse.AI.git
cd EduSynapse.AI
```

### 2. Install Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Obtain your API keys for Groq and Google Gemini from their respective websites ([Groq Console](https://console.groq.com/keys), [Google AI Studio](https://aistudio.google.com/app/apikey)).

You will also need a MongoDB connection URI. If you don't have one, you can set up a free cluster on [MongoDB Atlas](https://www.mongodb.com/cloud/atlas).

Create a `.env` file in the root directory of your project and add your environment variables:

```
GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key
MONGO_URI=your_mongodb_connection_string
MONGO_DB_NAME=EduSynapseDB
```

Replace `your_groq_api_key`, `your_gemini_api_key`, and `your_mongodb_connection_string` with your actual keys and URI. You can choose any name for `MONGO_DB_NAME`.

### 4. Run the Application

Start the FastAPI development server:

```bash
uvicorn app:app --host 0.0.0.0 --port 8001 --reload
```

The application will be accessible at `http://127.0.0.1:8001`.

## Usage

1.  **Access the Application**: Open your web browser and navigate to `http://localhost:8001`.
2.  **Signup/Login**: Register a new account or log in with existing credentials.
3.  **Agent Management**:
    *   Navigate to the "Agents Overview" to see existing agents.
    *   Go to "Agent Configuration" to create a new agent, define its personality, and select an LLM.
    *   Update or delete agents as needed.
4.  **Chat with Agents**:
    *   Select an agent from the "Agents Overview" or "Agent Configuration" page.
    *   Go to the "Chat" page to start a conversation with the selected agent.
    *   Your chat history will be saved and can be revisited.
