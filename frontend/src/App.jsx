import React, { useState } from "react";
import UploadSection from "./components/UploadSection";
import ChatSection from "./components/ChatSection";

function App() {
  const [docId, setDocId] = useState("");

  return (
    <div className="max-w-2xl mx-auto mt-10">
      <h1 className="text-2xl font-bold text-center mb-6">
        🤖 AI PDF Q&A Assistant
      </h1>

      <UploadSection onUploadSuccess={setDocId} />

      {docId && (
        <>
          <p className="mt-3 text-sm text-gray-500">
            Active Document ID: <strong>{docId}</strong>
          </p>
          <ChatSection docId={docId} />
        </>
      )}
    </div>
  );
}

export default App;
