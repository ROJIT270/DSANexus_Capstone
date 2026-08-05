import type { FC } from "react";
import { SourceDoc } from "./components/source-documents";
import DocIcon from "./icons/doc-icon";
import NewChatIcon from "./icons/new-chat-icon";
import type { ChatSession, SourceRef } from "./services/api";
import { MessageSquare } from "lucide-react";

interface SideBarProps {
  chats: ChatSession[];
  activeChatId: string;
  onSelectChat: (id: string) => void;
  onNewChat: () => void;
  sources: SourceRef[];
}

export const SideBar: FC<SideBarProps> = ({
  chats = [],
  activeChatId,
  onSelectChat,
  onNewChat,
  sources = [],
}) => {
  return (
    <div className="bg-white w-80 min-w-[280px] p-4 h-[calc(100vh-65px)] border-r border-gray-200 flex flex-col gap-4">
      {/* New Chat Action */}
      <button
        onClick={onNewChat}
        className="w-full flex items-center justify-center gap-2 bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2.5 px-4 rounded-xl transition shadow-sm cursor-pointer"
      >
        <NewChatIcon className="w-5 h-5 stroke-white" />
        <span>New Chat</span>
      </button>

      {/* Active Chat Sessions List */}
      <div className="flex flex-col gap-2">
        <h4 className="font-semibold text-xs uppercase tracking-wider text-gray-500 px-1">
          Active Sessions ({chats.length})
        </h4>
        <div className="flex flex-col gap-1 max-h-48 overflow-y-auto pr-1">
          {chats.length === 0 ? (
            <p className="text-xs text-gray-400 italic px-1 py-1">No active sessions</p>
          ) : (
            chats.map((chat) => {
              const isActive = chat.id === activeChatId;
              return (
                <button
                  key={chat.id}
                  onClick={() => onSelectChat(chat.id)}
                  className={`flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium text-left truncate transition ${isActive
                      ? "bg-indigo-50 text-indigo-700 font-bold border-l-4 border-indigo-600"
                      : "text-gray-700 hover:bg-gray-100"
                    }`}
                >
                  <MessageSquare className="w-3.5 h-3.5 shrink-0 text-indigo-500" />
                  <span className="truncate">{chat.title}</span>
                </button>
              );
            })
          )}
        </div>
      </div>

      <hr className="border-gray-200" />

      {/* Tracked Source Documents */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <h4 className="font-semibold text-xs uppercase tracking-wider text-gray-500 mb-2 px-1">
          Tracked Sources ({sources.length})
        </h4>
        <div className="flex-1 overflow-y-auto flex flex-col gap-3 pr-1">
          {sources.length === 0 ? (
            <div className="bg-gray-50 border border-gray-200 rounded-xl p-4 text-center">
              <p className="text-xs text-gray-500">No textbook sources referenced in this session yet.</p>
            </div>
          ) : (
            sources.map((item, idx) => (
              <SourceDoc
                key={idx}
                icon={<DocIcon />}
                title={item.source || "DSA Source"}
                pages={String(item.page || "N/A")}
                format={item.source?.toLowerCase().includes("pdf") ? "PDF text" : "RAG Vector"}
              />
            ))
          )}
        </div>
      </div>
    </div>
  );
};

