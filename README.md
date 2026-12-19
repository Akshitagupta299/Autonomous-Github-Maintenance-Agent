# Autonomous GitHub Repository Maintenance Agent

An AI-powered GitHub repository maintenance assistant that analyzes repository issues, identifies potential duplicates, recommends labels, and summarizes discussions — with human approval before executing any GitHub actions.

## Project Goal

The goal is to reduce repetitive repository maintenance work through AI-driven analysis and controlled automation while keeping developers in control of every action.

## MVP Features

- Automated issue triage
- Label recommendations and management
- Semantic duplicate issue detection
- Issue discussion summarization
- Human approval and activity logging

## Technology Stack

- **Language:** Python 3.13
- **Backend:** FastAPI
- **Agent Orchestration:** LangGraph
- **LLM:** Google Gemini API
- **GitHub Integration:** GitHub REST API, PyGithub
- **Database:** PostgreSQL
- **Vector Search:** pgvector
- **ORM & Migrations:** SQLAlchemy, Alembic
- **Frontend:** Streamlit
- **Testing:** Pytest
- **Deployment:** Docker

## Development Status

Currently in the initial project setup phase. Development will proceed incrementally, with testing throughout each milestone.

## Safety Approach

The agent recommends actions but does not independently execute GitHub write operations. Explicit human approval and backend validation are required before execution.