import axios from "axios";

const API_BASE = "http://127.0.0.1:5000"; // Flask server

// Upload PDF
export const uploadPDF = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await axios.post(`${API_BASE}/upload`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

  return response.data; // { message, doc_id }
};

// Ask Question
export const askQuestion = async (docId, query) => {
  const response = await axios.post(`${API_BASE}/ask`, {
    doc_id: docId,
    query: query,
  });

  return response.data; // { answer }
};
