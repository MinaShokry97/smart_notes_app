from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient
import os
import google.generativeai as genai
import json
from bson import ObjectId # Needed to handle MongoDB IDs

app = FastAPI(title="Smart Notes API")

# 1. MongoDB Connection Setup
# Fetch URL from environment variables or use localhost for testing
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_URL)
db = client.notes_database # Database name
notes_collection = db.notes # Collection name

# 2. Data Schema Definition

# Request model (User input)
class NoteCreate(BaseModel):
    content: str

# Response model (Includes summary and tags)
class NoteResponse(BaseModel):
    id: str
    content: str
    summary: str = ""
    tags: list[str] = []

# 3. API Endpoints

# GET endpoint to retrieve all notes
@app.get("/api/notes", response_model=list[NoteResponse])
async def get_notes():
    notes = []
    # Fetch all notes from the database
    cursor = notes_collection.find({})
    async for document in cursor:
        notes.append(
            NoteResponse(
                id=str(document["_id"]),
                content=document["content"],
                summary=document.get("summary", ""),
                tags=document.get("tags", [])
            )
        )
    return notes

# POST endpoint to create a new note
@app.post("/api/notes", response_model=NoteResponse)
async def create_note(note: NoteCreate):
    # Prepare note document for insertion
    new_note_dict = {
        "content": note.content,
        "summary": "",
        "tags": []
    }
    
    # Insert into database
    result = await notes_collection.insert_one(new_note_dict)
    
    # Return the created note with its new database ID
    return NoteResponse(
        id=str(result.inserted_id),
        content=new_note_dict["content"],
        summary=new_note_dict["summary"],
        tags=new_note_dict["tags"]
    )
# 4. Gemini AI Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    
# We use a fast model suitable for text tasks
ai_model = genai.GenerativeModel('gemini-1.5-flash')

# Request model for summarization
class SummarizeRequest(BaseModel):
    note_id: str

# POST endpoint to summarize a note using Gemini
@app.post("/api/notes/summarize")
async def summarize_note(request: SummarizeRequest):
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API Key is not configured")

    # 1. Find the note in the database
    note = await notes_collection.find_one({"_id": ObjectId(request.note_id)})
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    # 2. Prepare the prompt for Gemini
    prompt = f"""
    Analyze the following note and provide a brief summary and an array of relevant tags.
    Return strictly a valid JSON object with the keys "summary" (string) and "tags" (array of strings).
    Do not include markdown formatting like ```json.
    
    Note Content:
    {note['content']}
    """

    # 3. Call Gemini AI
    try:
        response = ai_model.generate_content(prompt)
        ai_result = json.loads(response.text)
        summary = ai_result.get("summary", "")
        tags = ai_result.get("tags", [])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI processing failed: {str(e)}")

    # 4. Update the note in the database with the new summary and tags
    await notes_collection.update_one(
        {"_id": ObjectId(request.note_id)},
        {"$set": {"summary": summary, "tags": tags}}
    )

    return {"message": "Note summarized successfully", "summary": summary, "tags": tags}

# DELETE endpoint to remove a specific note
@app.delete("/api/notes/{id}")
async def delete_note(id: str):
    result = await notes_collection.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")
    return {"message": "Note deleted successfully"}

# GET endpoint to retrieve all unique tags
@app.get("/api/tags")
async def get_tags():
    # MongoDB aggregation to get unique tags from all notes
    pipeline = [
        {"$unwind": "$tags"},
        {"$group": {"_id": "$tags"}},
        {"$sort": {"_id": 1}}
    ]
    cursor = notes_collection.aggregate(pipeline)
    tags = [doc["_id"] async for doc in cursor]
    return {"tags": tags}