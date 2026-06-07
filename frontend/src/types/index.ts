export interface Source {
  document_name: string;
  chunk_index: number;
  content: string;
  score: number;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  isStreaming?: boolean;
  timestamp: Date;
}

export interface DocumentInfo {
  id: string;
  name: string;
  collection_name: string;
  chunk_count: number;
  created_at: string;
}

export interface CollectionInfo {
  name: string;
  document_count: number;
  chunk_count: number;
}
