import { NavBar } from "../NavBar";
import { NewChat } from "../components/new-chat";
import { MatrixBackground } from "../components/MatrixBackground";
import { Cpu } from "lucide-react";
import { useEffect, useState } from "react";

interface User {
  id: number;
  fullname: string;
  email: string;
  profile_image?: string;
}

export const Dashboard = () => {
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const storedUser = localStorage.getItem("user");

    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }
  }, []);
  return (
    <div className="relative min-h-screen bg-[#0b0f19] text-white overflow-hidden flex flex-col font-sans">
      {/* Sci-Fi Matrix Canvas Animation Background */}
      <MatrixBackground />

      {/* Navigation Header */}
      <div className="relative z-10">
        <NavBar showSearch={false} showActions={false} />
      </div>

      {/* Main Content Area */}
      <div className="relative z-10 flex-1 flex flex-col justify-center items-center px-4 py-12 text-center">
        {/* Glassmorphic Sci-Fi Card */}
        <div className="max-w-2xl w-full bg-slate-900/70 border border-slate-700/50 backdrop-blur-xl p-8 sm:p-12 rounded-3xl shadow-2xl space-y-8 flex flex-col items-center">
          {/* Status Chip */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/10 border border-indigo-400/20 text-indigo-300 text-xs font-mono font-medium shadow-inner">
            <Cpu
              className="w-4 h-4 text-cyan-400 animate-spin"
              style={{ animationDuration: "6s" }}
            />
            <span>DSANexus Neural Core v2.2</span>
          </div>

          {/* Heading */}
          <div className="space-y-3">
            <h1 className="font-extrabold text-4xl sm:text-5xl tracking-tight bg-gradient-to-r from-white via-cyan-200 to-indigo-400 bg-clip-text text-transparent">
              Hello {user?.fullname || "User"}!
            </h1>
            <p className="text-slate-400 text-base sm:text-lg max-w-md mx-auto leading-relaxed">
              Your AI research assistant is online and ready. Start a fresh
              conversation to explore Data Structures & Algorithms.
            </p>
          </div>

          {/* Action Button Component */}
          <div className="w-full max-w-md">
            <NewChat />
          </div>
        </div>
      </div>
    </div>
  );
};
