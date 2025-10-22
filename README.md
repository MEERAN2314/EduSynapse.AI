# Reverser Agent Application

This project implements a custom reverser agent using FastAPI, Langchain, and Groq, with a user interface inspired by an agent builder.

## Features

*   **FastAPI Backend**: Provides API endpoints for the reverser agent.
*   **Langchain Integration**: Utilizes Langchain for building the AI agent.
*   **Groq LLM**: Leverages Groq for fast inference with the AI model.
*   **Custom UI**: A web-based user interface mimicking an agent builder, allowing interaction with the reverser agent.

## Project Structure

```
.
├── app.py              # FastAPI application with reverser agent logic
├── templates/          # Directory for HTML templates
│   └── index.html      # Frontend UI for the agent
├── .env                # Environment variables (e.g., GROQ_API_KEY)
├── README.md           # This file
└── requirements.txt    # Python dependencies
```

## Setup Instructions

Follow these steps to set up and run the application locally.

### 1. Clone the Repository

```bash
git clone https://github.com/kactlabs/linkedin-post-generator.git
cd linkedin-post-generator
```

### 2. Install Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

Or manually install:
```bash
pip install fastapi uvicorn python-dotenv langchain groq jinja2
```

### 3. Configure Groq API Key

Obtain your Groq API key from the [Groq website](https://console.groq.com/keys).

Create a `.env` file in the root directory of your project and add your API key:

```
GROQ_API_KEY=your_groq_api_key
```

Replace `your_groq_api_key` with your actual Groq API key.

### 4. Run the Application

Start the FastAPI development server:

```bash
python app.py
```

The application will be accessible at `http://127.0.0.1:8000`.

## Usage

1.  Open your web browser and navigate to `http://localhost:8000`.
2.  The agent builder UI will be displayed.
3.  Locate the "Reverser Agent" section.
4.  Enter text into the "Enter text to reverse:" textarea.
5.  Click the "Reverse Text" button.
6.  The reversed text will appear in the "Reversed Text:" textarea.

## Agent Functionality

The core logic for the reverser agent is defined in `app.py` using Langchain. It uses the Groq LLM to process and reverse the input text based on a simple prompt.
