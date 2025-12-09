# ReflectionAI 🔄

An AI-powered code generation API with self-reflection workflow using LangGraph and Groq.

## 🌟 Features

- **AI Code Generation**: Generate Python code from natural language requests
- **Self-Critique**: Automatically critique generated code for bugs and inefficiencies  
- **Code Refinement**: Refine code based on critique suggestions
- **Code Evaluation**: Score code on correctness, efficiency, and style
- **RESTFul API**: Clean FastAPI-based REST endpoints
- **LangSmith Tracing**: Full observability with LangChain tracing

## 🏗️ Architecture

```
ReflectionAI/
├── app/
│   ├── __init__.py          # Package init
│   ├── main.py               # FastAPI application
│   ├── config.py             # Configuration & settings
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py        # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   └── reflection_service.py  # LangGraph workflow
│   └── routes/
│       ├── __init__.py
│       └── reflection.py     # API endpoints
├── main.py                   # Entry point
├── .env                      # Environment variables
└── pyproject.toml            # Dependencies
```

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager
- Groq API Key
- LangChain API Key (optional, for tracing)

### Installation

```bash
# Clone the repository
cd ReflectionAI

# Install dependencies
uv sync

# Create .env file
cp .env.example .env
# Add your API keys to .env
```

### Environment Variables

Create a `.env` file with:

```env
GROQ_API_KEY=your_groq_api_key
LANGCHAIN_API_KEY=your_langchain_api_key
```

### Running the Server

```bash
# Development mode with auto-reload
.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using the entry point
.venv/bin/python main.py
```

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Endpoints

#### `GET /health`
Health check endpoint.

```bash
curl http://localhost:8000/health
```

#### `POST /api/v1/reflect`
Run the reflection workflow to generate, critique, and refine code.

```bash
curl -X POST http://localhost:8000/api/v1/reflect \
  -H "Content-Type: application/json" \
  -d '{"user_request": "Write a Python function to calculate fibonacci numbers"}'
```

#### `POST /api/v1/reflect/evaluate`
Run reflection workflow and evaluate both draft and refined code.

```bash
curl -X POST http://localhost:8000/api/v1/reflect/evaluate \
  -H "Content-Type: application/json" \
  -d '{"user_request": "Write a Python function to sort a list using quicksort"}'
```

## 🔄 Reflection Workflow

The workflow consists of three stages:

1. **Generator**: Creates initial code draft based on user request
2. **Critic**: Analyzes the draft for bugs, efficiency issues, and style problems
3. **Refiner**: Rewrites the code incorporating all suggested improvements

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Generator  │───▶│   Critic    │───▶│   Refiner   │
└─────────────┘    └─────────────┘    └─────────────┘
     │                   │                   │
     ▼                   ▼                   ▼
  Draft Code        Critique           Refined Code
```

## 🛠️ Tech Stack

- **FastAPI** - Modern web framework
- **LangGraph** - AI workflow orchestration
- **LangChain** - LLM integration
- **Groq** - Fast LLM inference
- **Pydantic** - Data validation
- **Rich** - Pretty terminal output

## 📝 License

MIT License
