import { DocumentInfo, Source } from "../types";

const BASE = "/api";

export async function uploadDocument(
  file: File,
  collectionName: string
): Promise<{ document_id: string; chunk_count: number }> {
  const form = new FormData();
  form.append("file", file);
  form.append("collection_name", collectionName);

  const res = await fetch(`${BASE}/documents/upload`, {
    method: "POST",
    body: form,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function listDocuments(collectionName: string): Promise<DocumentInfo[]> {
  const res = await fetch(`${BASE}/documents/?collection_name=${collectionName}`);
  if (!res.ok) throw new Error("Failed to fetch documents");
  return res.json();
}

export async function deleteDocument(
  documentId: string,
  collectionName: string
): Promise<void> {
  const res = await fetch(
    `${BASE}/documents/${documentId}?collection_name=${collectionName}`,
    { method: "DELETE" }
  );
  if (!res.ok) throw new Error("Failed to delete document");
}

export interface StreamCallbacks {
  onSources: (sources: Source[], conversationId: string) => void;
  onToken: (token: string) => void;
  onDone: () => void;
  onError: (error: Error) => void;
}

export async function streamChat(
  message: string,
  collectionName: string,
  conversationId: string | null,
  callbacks: StreamCallbacks
): Promise<void> {
  const res = await fetch(`${BASE}/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      collection_name: collectionName,
      conversation_id: conversationId,
    }),
  });

  if (!res.ok) {
    callbacks.onError(new Error("Chat request failed"));
    return;
  }

  const reader = res.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";

    for (const line of lines) {
      if (!line.startsWith("data: ")) continue;
      const raw = line.slice(6).trim();
      if (!raw) continue;

      try {
        const event = JSON.parse(raw);
        if (event.type === "sources") {
          callbacks.onSources(event.sources, event.conversation_id);
        } else if (event.type === "token") {
          callbacks.onToken(event.token);
        } else if (event.type === "done") {
          callbacks.onDone();
        }
      } catch {
        // ignore malformed lines
      }
    }
  }
}
