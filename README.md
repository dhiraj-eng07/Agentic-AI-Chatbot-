# AI Productivity Hub

An AI-powered productivity application with agentic capabilities for managing meetings, tasks, and notifications.

## Features

- Meeting summarization
- Task scheduling
- Reminder system
- Data retrieval
- Notification management
- Chat interface with multiple AI providers

## Architecture

- **Backend**: Python/FastAPI with agent-based architecture
- **Frontend**: React application
- **Database**: SQLite (configurable)
- **Integrations**: Google Calendar, Email, LLM providers

## Setup

1. Clone the repository
2. Navigate to the project directory
3. Run `docker-compose up --build`

## Development

- Backend: `cd backend/src && python main.py`
- Frontend: `cd frontend && npm start`

## Environment Variables

Copy `.env.example` to `.env` and fill in your API keys.