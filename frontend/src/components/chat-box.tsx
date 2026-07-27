import React, { useState } from "react";
import type { Message, SourceRef } from "../services/api";

interface ChatboxProps {
  messages: Message[];
  sources: SourceRef[];
  loading: boolean;
  onSendMessage: (query: string) => void;
}

export default function Chatbox({ messages, sources, loading, onSendMessage }: ChatboxProps) {
  const [input, setInput] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    onSendMessage(input);
    setInput("");
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-white">
      {/* Messages Scroll Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.map((msg, index) => (
          <div 
            key={index} 
            className={`p-4 rounded-xl max-w-2xl shadow-sm ${
              msg.role === 'user' ? 'bg-indigo-600 text-white ml-auto' : 'bg-gray-100 text-gray-800'
            }`}
          >
            <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
            
            {/* Textbook Citation & Page Number Badge */}
            {msg.source && msg.source !== "No Source" && (
              <div className="mt-3 text-xs border-t border-gray-200 pt-2 flex justify-between items-center opacity-85">
                <span className="font-semibold">📚 {msg.source}</span>
                <span className="bg-gray-200 text-gray-700 px-2 py-0.5 rounded font-mono">Page: {msg.page}</span>
              </div>
            )}
          </div>
        ))}
        {loading && <div className="text-gray-400 italic animate-pulse">Querying database, re-ranking chunks, and verifying via local LLM...</div>}
      </div>

      {/* Input Bar */}
      <form onSubmit={handleSubmit} className="p-4 border-t border-gray-200 flex gap-3 bg-white">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a data structures or algorithms question..."
          className="flex-1 border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:border-indigo-500 text-gray-800"
        />
        <button 
          type="submit" 
          disabled={loading}
          className="bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-3 rounded-lg font-medium transition disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
}