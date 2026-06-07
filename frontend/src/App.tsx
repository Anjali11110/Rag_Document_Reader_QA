import { useState } from "react";
import { Trash2, Bot } from "lucide-react";
import DocumentSidebar from "./components/DocumentSidebar";
import MessageList from "./components/MessageList";
import ChatInput from "./components/ChatInput";
import { useChat } from "./hooks/useChat";

export default function App() {
  const [collectionName, setCollectionName] = useState("default");
  const { messages, isLoading, sendMessage, clearMessages } = useChat(collectionName);

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      <DocumentSidebar
        collectionName={collectionName}
        onCollectionChange={(name) => {
          setCollectionName(name);
          clearMessages();
        }}
      />

      <main className="flex-1 flex flex-col min-w-0">
        <header className="h-14 bg-white border-b border-gray-200 flex items-center justify-between px-6 shrink-0">
          <div className="flex items-center gap-2">
            <Bot className="w-5 h-5 text-blue-600" />
            <h1 className="font-semibold text-gray-800">RAG Chat</h1>
            <span className="text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full">
              {collectionName}
            </span>
          </div>

          {messages.length > 0 && (
            <button
              onClick={clearMessages}
              className="flex items-center gap-1.5 text-xs text-gray-500 hover:text-red-500 px-2.5 py-1.5 rounded-lg hover:bg-red-50 transition-colors"
            >
              <Trash2 className="w-3.5 h-3.5" />
              Clear chat
            </button>
          )}
        </header>

        <MessageList messages={messages} />
        <ChatInput onSend={sendMessage} disabled={isLoading} />
      </main>
    </div>
  );
}
