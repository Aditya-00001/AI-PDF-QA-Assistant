import React from "react";

export default function AnswerBox({ chat }) {
  return (
    <div className="mt-4 p-3 border rounded-lg bg-gray-50 h-64 overflow-y-auto">
      {chat.length === 0 ? (
        <p className="text-gray-500 text-sm">No questions asked yet.</p>
      ) : (
        chat.map((item, idx) => (
          <div key={idx} className="mb-3">
            <p className="font-semibold text-blue-700">🧑 You: {item.q}</p>
            <p className="text-gray-800">🤖 AI: {item.a}</p>
            <hr className="my-2" />
          </div>
        ))
      )}
    </div>
  );
}
