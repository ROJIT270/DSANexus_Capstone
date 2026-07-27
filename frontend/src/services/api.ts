const API_BASE_URL = "http://localhost:8000";

export interface Message {
  role: "user" | "assistant";
  content: string;
  source?: string;
  page?: string;
  confidence?: number;
}

export interface SourceRef {
  source: string;
  page: string;
}

export const apiService = {
  async sendMessage(chatId: string, userQuery: string) {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chat_id: chatId, user_query: userQuery }),
    });
    
    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || "Failed to generate response");
    }
    return response.json();
  },

  async getAllChats() {
    const response = await fetch(`${API_BASE_URL}/chats`);
    if (!response.ok) throw new Error("Failed to fetch chats");
    return response.json();
  },

  async createNewChat() {
    const response = await fetch(`${API_BASE_URL}/chats/new`, { method: "POST" });
    if (!response.ok) throw new Error("Failed to create new chat");
    return response.json();
  },

  async getChatHistory(chatId: string) {
    const response = await fetch(`${API_BASE_URL}/chats/${chatId}`);
    if (!response.ok) throw new Error("Failed to fetch chat history");
    return response.json();
  },

  async getChatSources(chatId: string) {
    const response = await fetch(`${API_BASE_URL}/chats/${chatId}/sources`);
    if (!response.ok) throw new Error("Failed to fetch sources");
    return response.json();
  }
};