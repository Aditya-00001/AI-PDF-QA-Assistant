import React, { useState } from "react";
import { uploadPDF } from "../services/api";

export default function UploadSection({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => setFile(e.target.files[0]);

  const handleUpload = async () => {
    if (!file) return setStatus("Please select a PDF file first.");
    setLoading(true);
    setStatus("Uploading...");

    try {
      const res = await uploadPDF(file);
      setStatus("✅ File uploaded successfully!");
      onUploadSuccess(res.doc_id);
    } catch (err) {
      console.error(err);
      setStatus("❌ Upload failed. Try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-4 border rounded-lg shadow">
      <h2 className="font-semibold mb-2 text-lg">📤 Upload PDF</h2>
      <input type="file" accept=".pdf" onChange={handleFileChange} />
      <button
        onClick={handleUpload}
        disabled={loading}
        className="ml-2 px-3 py-1 bg-blue-500 text-white rounded hover:bg-blue-600"
      >
        {loading ? "Uploading..." : "Upload"}
      </button>
      <p className="text-sm mt-2">{status}</p>
    </div>
  );
}
