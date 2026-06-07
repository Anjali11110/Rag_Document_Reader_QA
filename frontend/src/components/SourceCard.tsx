import { useState } from "react";
import { ChevronDown, ChevronUp, BookOpen } from "lucide-react";
import { Source } from "../types";

interface Props {
  sources: Source[];
}

export default function SourceCard({ sources }: Props) {
  const [expanded, setExpanded] = useState(false);

  if (sources.length === 0) return null;

  return (
    <div className="mt-2 border border-gray-200 rounded-lg overflow-hidden text-xs">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-3 py-2 bg-gray-50 hover:bg-gray-100 text-gray-600 font-medium"
      >
        <span className="flex items-center gap-1.5">
          <BookOpen className="w-3.5 h-3.5" />
          {sources.length} source{sources.length > 1 ? "s" : ""}
        </span>
        {expanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
      </button>

      {expanded && (
        <div className="divide-y divide-gray-100">
          {sources.map((s, i) => (
            <div key={i} className="px-3 py-2 bg-white">
              <div className="flex items-center justify-between mb-1">
                <span className="font-medium text-blue-700 truncate max-w-[200px]">
                  {s.document_name}
                </span>
                <span className="text-gray-400 shrink-0 ml-2">
                  score: {(s.score * 100).toFixed(0)}%
                </span>
              </div>
              <p className="text-gray-500 line-clamp-3">{s.content}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
