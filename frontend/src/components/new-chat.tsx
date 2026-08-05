
import { Link } from "react-router-dom";
import { PlusCircle, Sparkles } from "lucide-react";

export const NewChat = () => {
  return (
    <Link to="/chat-page" className="group block">
      <div className="relative overflow-hidden flex items-center gap-4 bg-gradient-to-r from-indigo-600 via-indigo-700 to-indigo-900 p-5 px-7 rounded-2xl border border-indigo-400/30 shadow-xl shadow-indigo-900/20 backdrop-blur-md transition-all duration-300 transform group-hover:-translate-y-1 group-hover:shadow-2xl group-hover:shadow-indigo-500/30 group-hover:border-indigo-400">
        <div className="absolute inset-0 bg-gradient-to-r from-cyan-500/10 via-transparent to-indigo-500/10 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
        <div className="w-12 h-12 rounded-xl bg-white/10 flex items-center justify-center backdrop-blur-sm border border-white/20 group-hover:scale-110 group-hover:bg-white/20 transition-transform duration-300">
          <PlusCircle className="w-6 h-6 text-white stroke-[2.5]" />
        </div>
        <div className="relative z-10">
          <div className="flex items-center gap-2">
            <p className="font-bold text-xl text-white tracking-wide">Create New Chat</p>
            <Sparkles className="w-4 h-4 text-cyan-300 animate-pulse" />
          </div>
          <p className="text-sm text-indigo-200 mt-0.5">Start a fresh AI-powered session with live RAG engine</p>
        </div>
      </div>
    </Link>
  );
};

