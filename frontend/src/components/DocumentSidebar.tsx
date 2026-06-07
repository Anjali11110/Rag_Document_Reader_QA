import React, { useState, useEffect, useRef } from "react";
import {
  Upload,
  Trash2,
  FileText,
  Loader2,
  ChevronDown,
  ChevronUp,
  Database,
} from "lucide-react";
import { DocumentInfo } from "../types";
import { uploadDocument, listDocuments, deleteDocument } from "../api/client";

interface Props {
  collectionName: string;
  onCollectionChange: (name: string) => void;
}

export default function DocumentSidebar({ collectionName, onCollectionChange }: Props) {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [showDocs, setShowDocs] = useState(true);
  const fileRef = useRef<HTMLInputElement>(null);

  const fetchDocs = async () => {
    try {
      const docs = await listDocuments(collectionName);
      setDocuments(docs);
    } catch {
      // silent
    }
  };

  useEffect(() => {
    fetchDocs();
  }, [collectionName]);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setError("");
    setUploadProgress(`Uploading ${file.name}...`);

    try {
      const result = await uploadDocument(file, collectionName);
      setUploadProgress(`Indexed ${result.chunk_count} chunks`);
      await fetchDocs();
      setTimeout(() => setUploadProgress(""), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
      setUploadProgress("");
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const handleDelete = async (docId: string) => {
    try {
      await deleteDocument(docId, collectionName);
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
    } catch {
      setError("Failed to delete document");
    }
  };

  return (
    <aside className="w-72 bg-white border-r border-gray-200 flex flex-col h-full">
      <div className="p-4 border-b border-gray-200">
        <h2 className="text-sm font-semibold text-gray-700 flex items-center gap-2">
          <Database className="w-4 h-4" />
          Knowledge Base
        </h2>

        <div className="mt-3">
          <label className="text-xs text-gray-500 block mb-1">Collection</label>
          <input
            type="text"
            value={collectionName}
            onChange={(e) => onCollectionChange(e.target.value.trim() || "default")}
            className="w-full text-sm px-3 py-1.5 rounded-lg border border-gray-200 focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="default"
          />
        </div>

        <button
          onClick={() => fileRef.current?.click()}
          disabled={uploading}
          className="mt-3 w-full flex items-center justify-center gap-2 px-3 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {uploading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Upload className="w-4 h-4" />
          )}
          {uploading ? "Uploading..." : "Upload Document"}
        </button>
        <input
          ref={fileRef}
          type="file"
          accept=".pdf,.txt,.md"
          className="hidden"
          onChange={handleUpload}
        />

        {uploadProgress && (
          <p className="mt-2 text-xs text-green-600 text-center">{uploadProgress}</p>
        )}
        {error && (
          <p className="mt-2 text-xs text-red-500 text-center">{error}</p>
        )}
        <p className="mt-1 text-xs text-gray-400 text-center">PDF, TXT, MD supported</p>
      </div>

      <div className="flex-1 overflow-hidden flex flex-col">
        <button
          onClick={() => setShowDocs(!showDocs)}
          className="w-full flex items-center justify-between px-4 py-2 text-xs font-medium text-gray-500 hover:text-gray-700 hover:bg-gray-50"
        >
          <span>Documents ({documents.length})</span>
          {showDocs ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
        </button>

        {showDocs && (
          <div className="flex-1 overflow-y-auto scrollbar-thin px-3 pb-3 space-y-1.5">
            {documents.length === 0 ? (
              <p className="text-xs text-gray-400 text-center py-6">
                No documents yet. Upload one above.
              </p>
            ) : (
              documents.map((doc) => (
                <div
                  key={doc.id}
                  className="flex items-start gap-2 p-2.5 rounded-lg bg-gray-50 hover:bg-gray-100 group"
                >
                  <FileText className="w-4 h-4 text-blue-500 mt-0.5 shrink-0" />
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-medium text-gray-700 truncate">{doc.name}</p>
                    <p className="text-xs text-gray-400">{doc.chunk_count} chunks</p>
                  </div>
                  <button
                    onClick={() => handleDelete(doc.id)}
                    className="opacity-0 group-hover:opacity-100 p-1 rounded text-gray-400 hover:text-red-500 transition-all"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </aside>
  );
}
