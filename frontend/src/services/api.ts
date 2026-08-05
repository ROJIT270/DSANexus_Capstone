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

export interface ChatSession {
  id: string;
  title: string;
}

export const apiService = {
  /**
   * System health check endpoint (/health)
   */
  async checkHealth(): Promise<{ status: string; service?: string }> {
    const response = await fetch(`${API_BASE_URL}/health`);
    if (!response.ok) throw new Error("Backend service is unhealthy");
    return response.json();
  },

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

  /**
   * Streams chat response token-by-token and metadata via SSE
   */
  async sendMessageStream(
    chatId: string,
    userQuery: string,
    onMetadata: (meta: { source?: string; page?: string; confidence?: number; title?: string }) => void,
    onChunk: (token: string) => void,
    onComplete?: () => void,
    onError?: (error: Error) => void
  ) {
    try {
      const response = await fetch(`${API_BASE_URL}/chat/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_id: chatId, user_query: userQuery }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Failed to initiate stream");
      }

      if (!response.body) {
        throw new Error("Readable stream body not supported on response");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          const trimmed = line.trim();
          if (!trimmed.startsWith("data:")) continue;
          
          const rawData = trimmed.replace("data:", "").trim();
          if (rawData === "[DONE]") {
            if (onComplete) onComplete();
            return;
          }

          try {
            const parsed = JSON.parse(rawData);
            if (parsed.error) {
              throw new Error(parsed.error);
            }
            if (parsed.type === "metadata") {
              onMetadata({
                source: parsed.source,
                page: parsed.page,
                confidence: parsed.confidence,
                title: parsed.title,
              });
            } else if (parsed.token) {
              onChunk(parsed.token);
            }
          } catch (parseError) {
            // Ignore incomplete chunk fragments until full line arrives
          }
        }
      }

      if (onComplete) onComplete();
    } catch (error: any) {
      if (onError) {
        onError(error);
      } else {
        throw error;
      }
    }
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