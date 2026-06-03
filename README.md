# Smart Note-Taking App with LLM Summarizer v1.0

## 📝 Short Project Summary
This project is a full-stack smart note-taking application designed to let users input freeform notes and automatically summarize and categorize them using AI. Built within a Docker Compose environment, the application provides a seamless, containerized workflow demonstrating modern web development practices and artificial intelligence integration. 

## 🏗️ Frontend + Backend Overview
The application is structured into three main containerized services:

**Frontend (React SPA):** A Single Page Application built using React (Vite). It provides an intuitive user interface for users to save, view, and delete past notes. It also includes an async loading indicator (disabling the summarize button) to enhance UX while waiting for LLM calls.
**Backend (FastAPI):** A fast, modern RESTful API backend built with Python and FastAPI. It manages database connections, handles CRUD operations for the notes, and acts as the bridge to the Gemini AI model. It natively supports OpenAPI for easy endpoint testing.
**Database (MongoDB):** Selected as the database engine. MongoDB's document-based structure is perfectly suited for handling the JSON data structures returned by the AI (specifically handling dynamic arrays of tags).

## 📊 Data Schema
The database stores notes as individual documents. The schema is defined in the backend using Pydantic models to ensure data validation.

{
  "_id": "64b5f8e... (MongoDB Auto-generated ObjectId)",
  "content": "Meeting with product team... discussed Q3 roadmap...", 
  "summary": "Discussed Q3 goals with product team.",
  "tags": ["product", "roadmap"]
}

Note: The content is user-generated, while the summary and tags are populated by the Gemini AI response.

## 🤖 Gemini Studio Integration
The backend utilizes the google-generativeai SDK to communicate with Gemini Studio. When a user requests a note summary:
1. The backend retrieves the note's original content from MongoDB.
2. It sends a carefully crafted prompt to the gemini-1.5-flash model.
3. The prompt explicitly instructs the LLM to return a raw JSON object containing only a "summary" string and a "tags" array.
4. The backend parses this JSON and updates the database document accordingly.

## 🚀 Getting Started & How to Run It

### Prerequisites
Docker and Docker Compose installed on your machine.
A valid Gemini API Key.

### Steps to Run
1.  **Clone or setup the repository** locally.
2.  **Add your API Key:** Open the docker-compose.yml file and replace your_gemini_api_key_here with your actual Gemini API Key.
3.  **Build and Run:** Open your terminal in the root directory of the project and execute the following command:
    docker compose up --build
4.  **Access the App:**
    * Frontend UI: http://localhost:5173
    * Backend API Docs: http://localhost:8000/docs

Note: Saved notes persist via Docker volumes, meaning your data will not be lost if the containers are stopped or restarted.

## 🌐 API Routes and Usage
The FastAPI backend exposes the following REST endpoints:

POST /api/notes: Creates a new note. Expects a JSON body with content.
GET /api/notes: Retrieves all saved notes, including their summaries and tags.
DELETE /api/notes/{id}: Deletes a specific note by its MongoDB ID.
POST /api/notes/summarize: Triggers the Gemini AI integration. Expects a JSON body with { "note_id": "..." }. It updates the note with a generated summary and tags.
GET /api/tags: Aggregates and returns a list of all unique tags generated across all notes.

## ⚠️ Limitations & Known Issues
**Single User Environment:** There is no authentication or multi-user support; all notes are stored in a single shared collection.
**LLM Hallucinations/Formatting:** While the prompt enforces strict JSON output, unexpected characters from the AI response could theoretically cause parsing errors (though managed by backend try-except blocks).
**Overwriting Summaries:** Generating a summary for a note that already has one will overwrite the previous summary without asking for confirmation.
