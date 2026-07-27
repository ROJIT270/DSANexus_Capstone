import React, { useState, useEffect } from "react";
import { apiService } from "../services/api";
import type { Message, SourceRef } from "../services/api";
import Chatbox from "../components/chat-box";
import { NavBar } from "../NavBar";
import { SideBar } from "../SideBar";

export const ChatPage = () => {
  const [chatId, setChatId] = useState<string>("default_api_chat");
  const [messages, setMessages] = useState<Message[]>([]);
  const [sources, setSources] = useState<SourceRef[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const loadChatSession = async (id: string) => {
    try {
      const historyData = await apiService.getChatHistory(id);
      setMessages(historyData.messages || []);

      const sourceData = await apiService.getChatSources(id);
      setSources(sourceData.sources || []);
    } catch (err) {
      console.error("Error loading session:", err);
    }
  };

  // Load history & sources whenever chatId changes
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
    // Optimistically add user message
    setMessages((prev) => [...prev, { role: "user", content: userQuery }]);

    try {
      const data = await apiService.sendMessage(chatId, userQuery);

      // Add assistant response with citations and page numbers
      setMessages((prev) => [
        ...prev, 
        { 
          role: "assistant", 
          content: data.reply, 
          source: data.source, 
          page: data.page,
          confidence: data.confidence 
        }
      ]);

      // Refresh tracked sources for the drawer
      const sourceData = await apiService.getChatSources(chatId);
      setSources(sourceData.sources || []);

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
      setChatId(newChat.chat_id);
      setMessages([]);
      setSources([]);
    } catch (err) {
      console.error("Failed to start new chat:", err);
    }
  };

  return (
    <div className="h-screen w-screen bg-[#F6F6F8] overflow-x-hidden flex flex-col">
      <NavBar />
      <div className="flex flex-1 overflow-hidden">
        {/* Pass session control down to your Sidebar */}
        <SideBar chatId={chatId} onNewChat={handleNewChat} />
        
        {/* Pass messages, loading state, and send handler down to your Chatbox */}
        <Chatbox 
          messages={messages} 
          sources={sources} 
          loading={loading} 
          onSendMessage={handleSendMessage} 
        />
      </div>
    </div>
  );
};