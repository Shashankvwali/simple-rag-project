import { useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [inputText, setInputText] = useState("");
  const [status, setStatus] = useState("");

  const ask = async () => {
    try {
      setAnswer("Thinking...");
      const res = await fetch("http://localhost:8000/query_rag/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });

      const data = await res.json();
      setAnswer(data.answer || data.error);
    } catch (err) {
      setAnswer("Error querying backend: " + err.message);
    }
  };

  const addDocument = async () => {
    try {
      setStatus("Adding...");
      const res = await fetch("http://localhost:8000/add_document/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: inputText }),
      });

      const data = await res.json();
      if (data.status === "stored") {
        setStatus("Document added successfully!");
        setInputText("");
      } else {
        setStatus("Error: " + JSON.stringify(data));
      }
    } catch (err) {
      setStatus("Error connecting to backend: " + err.message);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>RAG Verification System</h1>
      </header>
      
      <main className="container">
        <section className="card">
          <h2>1. Add Knowledge</h2>
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="Paste text here to add to the knowledge base..."
            rows={4}
          />
          <button onClick={addDocument}>Add Document</button>
          {status && <p className="status">{status}</p>}
        </section>

        <section className="card">
          <h2>2. Ask a Question</h2>
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask something about the documents..."
          />
          <button onClick={ask}>Ask</button>
          <div className="answer-box">
            <strong>Answer:</strong>
            <p>{answer}</p>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
