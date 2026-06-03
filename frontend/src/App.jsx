import { useState, useEffect } from 'react';
import axios from 'axios';

// Base URL for our FastAPI backend
const API_BASE_URL = 'http://localhost:8000/api';

function App() {
  const [notes, setNotes] = useState([]);
  const [newContent, setNewContent] = useState("");
  const [loadingId, setLoadingId] = useState(null); // Track which note is summarizing

  // Load notes when the app starts
  useEffect(() => {
    fetchNotes();
  }, []);

  // GET: Fetch all notes from the backend
  const fetchNotes = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/notes`);
      setNotes(response.data);
    } catch (error) {
      console.error("Error fetching notes:", error);
    }
  };

  // POST: Create a new note
  const handleAddNote = async () => {
    if (!newContent.trim()) return;
    try {
      await axios.post(`${API_BASE_URL}/notes`, { content: newContent });
      setNewContent(""); // Clear input
      fetchNotes(); // Refresh list
    } catch (error) {
      console.error("Error adding note:", error);
    }
  };

  // DELETE: Remove a note
  const handleDelete = async (id) => {
    try {
      await axios.delete(`${API_BASE_URL}/notes/${id}`);
      fetchNotes(); // Refresh list
    } catch (error) {
      console.error("Error deleting note:", error);
    }
  };

  // POST: Summarize note using Gemini AI
  const handleSummarize = async (id) => {
    setLoadingId(id); // Show loading indicator for this specific note
    try {
      await axios.post(`${API_BASE_URL}/notes/summarize`, { note_id: id });
      fetchNotes(); // Refresh list to show summary and tags
    } catch (error) {
      console.error("Error summarizing note:", error);
      alert("Failed to summarize note. Check backend logs.");
    } finally {
      setLoadingId(null); // Hide loading indicator
    }
  };

  // Simple inline styles for quick setup
  const styles = {
    container: { fontFamily: "Arial", padding: "20px", maxWidth: "600px", margin: "auto" },
    input: { width: "100%", height: "80px", marginBottom: "10px", padding: "10px" },
    button: { padding: "10px 15px", cursor: "pointer", marginRight: "10px" },
    noteCard: { border: "1px solid #ccc", padding: "15px", marginBottom: "15px", borderRadius: "5px" },
    tag: { backgroundColor: "#eee", padding: "5px", marginRight: "5px", borderRadius: "3px", fontSize: "12px" }
  };

  return (
    <div style={styles.container}>
      <h2>Smart Note-Taking App</h2>
      
      {/* Note Input Area */}
      <textarea 
        style={styles.input}
        placeholder="Write your note here..." 
        value={newContent} 
        onChange={(e) => setNewContent(e.target.value)} 
      />
      <br />
      <button style={styles.button} onClick={handleAddNote}>Save Note</button>

      <hr style={{ margin: "20px 0" }} />

      {/* Notes List Area */}
      <h3>Your Notes</h3>
      {notes.length === 0 ? <p>No notes found.</p> : null}
      
      {notes.map((note) => (
        <div key={note.id} style={styles.noteCard}>
          <p><strong>Content:</strong> {note.content}</p>
          
          {/* Show summary if it exists */}
          {note.summary && <p><strong>Summary:</strong> {note.summary}</p>}
          
          {/* Show tags if they exist */}
          {note.tags && note.tags.length > 0 && (
            <p><strong>Tags:</strong> {note.tags.map(tag => <span key={tag} style={styles.tag}>{tag}</span>)}</p>
          )}

          {/* Action Buttons */}
          <button 
            style={styles.button} 
            onClick={() => handleSummarize(note.id)}
            disabled={loadingId === note.id}
          >
            {loadingId === note.id ? "Summarizing..." : "Summarize with AI"}
          </button>
          
          <button style={styles.button} onClick={() => handleDelete(note.id)}>Delete</button>
        </div>
      ))}
    </div>
  );
}

export default App;