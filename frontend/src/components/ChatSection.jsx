import React, { useState } from "react";
import { askQuestion } from "../services/api";
import AnswerBox from "./AnswerBox";

export default function ChatSection({ docId }) {
  const [question, setQuestion] = useState("");
  const [chat, setChat] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleAsk = async () => {
    if (!docId) return alert("Please upload a PDF first!");
    if (!question.trim()) return;
    setLoading(true);

    const newChat = [...chat, { q: question, a: "..." }];
    setChat(newChat);

    try {
      const res = await askQuestion(docId, question);
      const updatedChat = newChat.map((item, i) =>
        i === newChat.length - 1 ? { ...item, a: res.answer } : item
      );
      setChat(updatedChat);
    } catch (err) {
      console.error(err);
      alert("Error fetching answer");
    } finally {
      setQuestion("");
      setLoading(false);
    }
  };

  return (
    <div className="p-4 mt-4 border rounded-lg shadow">
      <h2 className="font-semibold mb-2 text-lg">💬 Ask a Question</h2>
      <div className="flex gap-2">
        <input
          type="text"
          className="border p-2 flex-1 rounded"
          placeholder="Ask your question..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button
          onClick={handleAsk}
          disabled={loading}
          className="px-3 py-1 bg-green-500 text-white rounded hover:bg-green-600"
        >
          {loading ? "Thinking..." : "Ask"}
        </button>
      </div>

      <AnswerBox chat={chat} />
    </div>
  );
}
