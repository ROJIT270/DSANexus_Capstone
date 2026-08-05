import { useState, useEffect } from "react";
import { apiService } from "../services/api";
import type { Message, SourceRef, ChatSession } from "../services/api";
import Chatbox from "../components/chat-box";
import { NavBar } from "../NavBar";
import { SideBar } from "../SideBar";

export const ChatPage = () => {
  const [chatId, setChatId] = useState<string>("default_api_chat");
  const [chats, setChats] = useState<ChatSession[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [sources, setSources] = useState<SourceRef[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [healthStatus, setHealthStatus] = useState<string>("healthy");

  // Check backend engine health status on mount
  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const res = await apiService.checkHealth();
        if (active) setHealthStatus(res.status === "healthy" ? "healthy" : "unhealthy");
      } catch (err) {
        if (active) setHealthStatus("unhealthy");
        console.error("Health check failed:", err);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  // Fetch list of active chat sessions from GET /chats
  const loadChatsList = async () => {
    try {
      const data = await apiService.getAllChats();
      const list: ChatSession[] = Array.isArray(data) ? data : data?.chats || [];
      setChats(list);
    } catch (err) {
      console.error("Error fetching chats list:", err);
    }
  };

  useEffect(() => {
    loadChatsList();
  }, [chatId]);

  // Load message history and tracked sources for a specific chat_id
  const loadChatSession = async (id: string) => {
    try {
      const historyData = await apiService.getChatHistory(id);
      const msgs = Array.isArray(historyData)
        ? historyData
        : historyData?.messages || [];
      setMessages(msgs);

      const sourceData = await apiService.getChatSources(id);
      const srcs = Array.isArray(sourceData)
        ? sourceData
        : sourceData?.sources || [];
      setSources(srcs);
    } catch (err) {
      console.error("Error loading session:", err);
    }
  };

  // Load history & sources whenever active chatId changes
  useEffect(() => {
    let active = true;
    (async () => {
      if (!active) return;
      try {
        await loadChatSession(chatId);
      } catch (err) {
        console.error("Error loading session (effect):", err);
      }
    })();
    return () => {
      active = false;
    };
  }, [chatId]);

  const handleSendMessage = async (userQuery: string) => {
    if (!userQuery.trim() || loading) return;

    setLoading(true);
    setMessages((prev) => [
      ...prev,
      { role: "user", content: userQuery },
      { role: "assistant", content: "" }
    ]);

    try {
      await apiService.sendMessageStream(
        chatId,
        userQuery,
        (meta) => {
          if (meta.title) {
            setChats((prev) =>
              prev.map((c) => (c.id === chatId ? { ...c, title: meta.title! } : c))
            );
          }
          setMessages((prev) => {
            const lastIndex = prev.length - 1;
            const updated = [...prev];
            updated[lastIndex] = {
              ...updated[lastIndex],
              source: meta.source,
              page: meta.page,
              confidence: meta.confidence,
            };
            return updated;
          });
        },
        (token) => {
          setMessages((prev) => {
            const lastIndex = prev.length - 1;
            const updated = [...prev];
            updated[lastIndex] = {
              ...updated[lastIndex],
              content: updated[lastIndex].content + token
            };
            return updated;
          });
        },
        async () => {
          try {
            const sourceData = await apiService.getChatSources(chatId);
            const srcs = Array.isArray(sourceData) ? sourceData : sourceData?.sources || [];
            setSources(srcs);
            await loadChatsList();
          } catch (err) {
            console.error("Error refreshing sources & chats:", err);
          }
        },
        (err) => {
          console.error("Streaming error:", err);
          setMessages((prev) => {
            const lastIndex = prev.length - 1;
            const updated = [...prev];
            updated[lastIndex] = {
              ...updated[lastIndex],
              content: updated[lastIndex].content + "\n\n[Error: Stream interrupted.]"
            };
            return updated;
          });
        }
      );
    } catch (err) {
      console.error("Chat error:", err);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error: Could not reach the DSANexus backend engine." }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleNewChat = async () => {
    try {
      const newChat = await apiService.createNewChat();
      const newId = newChat.chat_id || newChat.chatId || "default_api_chat";
      setChatId(newId);
      setMessages([]);
      setSources([]);
      await loadChatsList();
    } catch (err) {
      console.error("Failed to start new chat:", err);
    }
  };

  const handleSelectChat = (selectedId: string) => {
    setChatId(selectedId);
  };

  const filteredSources = sources.filter((item) => {
    const sourceName = item.source || "";
    const pageStr = String(item.page || "");
    return (
      sourceName.toLowerCase().includes(searchQuery.toLowerCase()) ||
      pageStr.includes(searchQuery)
    );
  });

  return (
    <div className="h-screen w-screen bg-[#F6F6F8] overflow-x-hidden flex flex-col">
      <NavBar
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        healthStatus={healthStatus}
      />
      <div className="flex flex-1 overflow-hidden">
        <SideBar
          chats={chats}
          activeChatId={chatId}
          onSelectChat={handleSelectChat}
          onNewChat={handleNewChat}
          sources={filteredSources}
        />

        <Chatbox
          messages={messages}
          sources={filteredSources}
          loading={loading}
          onSendMessage={handleSendMessage}
        />
      </div>
    </div>
  );
};