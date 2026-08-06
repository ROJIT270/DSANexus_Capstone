import React, { useState, useEffect, useRef } from "react";
import type { Message, SourceRef } from "../services/api";
import MermaidDiagram from "./MermaidDiagram";
import katex from "katex";
import "katex/dist/katex.min.css";

interface ChatboxProps {
  messages: Message[];
  sources: SourceRef[];
  loading: boolean;
  onSendMessage: (query: string) => void;
}

interface Token {
  type: 'text' | 'mermaid' | 'code' | 'block-math' | 'inline-math';
  content: string;
  lang?: string;
}

function LaTeXBlock({ math }: { math: string }) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (containerRef.current) {
      try {
        katex.render(math, containerRef.current, {
          displayMode: true,
          throwOnError: false,
        });
      } catch (err) {
        console.error("Katex error:", err);
        containerRef.current.textContent = math;
      }
    }
  }, [math]);

  return <div ref={containerRef} className="my-3 overflow-x-auto py-1 max-w-full text-slate-900" />;
}

function LaTeXInline({ math }: { math: string }) {
  const containerRef = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    if (containerRef.current) {
      try {
        katex.render(math, containerRef.current, {
          displayMode: false,
          throwOnError: false,
        });
      } catch (err) {
        console.error("Katex error:", err);
        containerRef.current.textContent = math;
      }
    }
  }, [math]);

  return <span ref={containerRef} className="inline-block font-serif text-slate-900 mx-0.5" />;
}

function highlightCode(code: string, _lang: string): React.ReactNode {
  const keywords = /\b(def|class|import|from|return|const|let|var|function|if|else|for|while|in|as|with|try|except|catch|finally|public|private|protected|static|void|int|float|double|string|bool|boolean|struct|new|delete|nullptr|NULL|using|namespace|return)\b/g;
  const strings = /(["'`])(.*?)\1/g;
  const comments = /(\/\/.*|#.*)/g;

  const lines = code.split('\n');
  return lines.map((line, idx) => {
    let escaped = line
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");

    escaped = escaped.replace(comments, '<span class="text-slate-500 font-normal">$1</span>');
    escaped = escaped.replace(strings, '<span class="text-amber-300">$1$2$1</span>');
    escaped = escaped.replace(keywords, '<span class="text-rose-400 font-semibold">$1</span>');

    return (
      <div key={idx} className="table-row">
        <span className="table-cell text-slate-500 select-none text-right pr-4 text-xs font-mono w-6">{idx + 1}</span>
        <span className="table-cell whitespace-pre font-mono text-sm leading-relaxed" dangerouslySetInnerHTML={{ __html: escaped || ' ' }} />
      </div>
    );
  });
}

function CodeBlock({ lang, code }: { lang: string; code: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(code.trim());
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="my-4 rounded-xl overflow-hidden border border-slate-700 bg-slate-950 shadow-md">
      <div className="flex justify-between items-center px-4 py-2 bg-slate-900 border-b border-slate-800 text-slate-300 text-xs font-semibold font-sans">
        <span className="uppercase text-slate-400">{lang || 'code'}</span>
        <button
          onClick={handleCopy}
          className="flex items-center gap-1.5 hover:text-white transition duration-150 focus:outline-none cursor-pointer"
        >
          {copied ? (
            <>
              <svg className="w-3.5 h-3.5 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" />
              </svg>
              <span className="text-green-400">Copied!</span>
            </>
          ) : (
            <>
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3" />
              </svg>
              <span>Copy code</span>
            </>
          )}
        </button>
      </div>
      <pre className="p-4 overflow-x-auto text-slate-100 font-mono text-sm max-w-full">
        <div className="table w-full">
          {highlightCode(code.trim(), lang)}
        </div>
      </pre>
    </div>
  );
}

function renderTextLineWithFormatting(line: string, isUser: boolean): React.ReactNode {
  const parts: React.ReactNode[] = [];
  let lastIdx = 0;
  const regex = /(\*\*.*?\*\*|\*.*?\*|`.*?`)/g;
  let match;

  while ((match = regex.exec(line)) !== null) {
    if (match.index > lastIdx) {
      parts.push(line.substring(lastIdx, match.index));
    }
    const token = match[0];
    if (token.startsWith('**') && token.endsWith('**')) {
      parts.push(<strong key={match.index} className={isUser ? "font-semibold text-white" : "font-semibold text-slate-900"}>{token.slice(2, -2)}</strong>);
    } else if (token.startsWith('*') && token.endsWith('*')) {
      parts.push(<em key={match.index} className="italic">{token.slice(1, -1)}</em>);
    } else if (token.startsWith('`') && token.endsWith('`')) {
      parts.push(<code key={match.index} className={isUser ? "bg-indigo-500/50 text-white px-1.5 py-0.5 rounded font-mono text-xs" : "bg-gray-200 text-rose-600 px-1.5 py-0.5 rounded font-mono text-xs"}>{token.slice(1, -1)}</code>);
    }
    lastIdx = regex.lastIndex;
  }

  if (lastIdx < line.length) {
    parts.push(line.substring(lastIdx));
  }

  return <>{parts}</>;
}

function renderTextToken(text: string, isUser: boolean): React.JSX.Element {
  const lines = text.split('\n');
  const textClass = isUser ? "text-white" : "text-slate-800";
  return (
    <div className="space-y-2">
      {lines.map((line, idx) => {
        const trimmed = line.trim();
        if (!trimmed) return <div key={idx} className="h-2" />;

        if (trimmed.startsWith('- ') || trimmed.startsWith('* ')) {
          return (
            <li key={idx} className={`list-disc ml-6 ${textClass}`}>
              {renderTextLineWithFormatting(line.replace(/^[-*]\s*/, ''), isUser)}
            </li>
          );
        }

        const orderedMatch = trimmed.match(/^(\d+)\.\s(.*)/);
        if (orderedMatch) {
          return (
            <li key={idx} className={`list-decimal ml-6 ${textClass}`}>
              {renderTextLineWithFormatting(orderedMatch[2], isUser)}
            </li>
          );
        }

        return (
          <p key={idx} className={`whitespace-pre-wrap leading-relaxed ${textClass}`}>
            {renderTextLineWithFormatting(line, isUser)}
          </p>
        );
      })}
    </div>
  );
}

function tokenize(text: string): Token[] {
  const tokens: Token[] = [];
  let index = 0;

  while (index < text.length) {
    const remaining = text.substring(index);

    const mermaidMatch = remaining.match(/^```mermaid\s*\n([\s\S]*?)(?:```|$)/i);
    if (mermaidMatch) {
      tokens.push({ type: 'mermaid', content: mermaidMatch[1].trim() });
      index += mermaidMatch[0].length;
      continue;
    }

    const codeMatch = remaining.match(/^```(\w*)\s*\n([\s\S]*?)```/);
    if (codeMatch) {
      tokens.push({
        type: 'code',
        lang: codeMatch[1] || 'text',
        content: codeMatch[2]
      });
      index += codeMatch[0].length;
      continue;
    }

    const fallbackCodeMatch = remaining.match(/^`(\w+)\s*\n([\s\S]*?)`/);
    if (fallbackCodeMatch) {
      tokens.push({
        type: 'code',
        lang: fallbackCodeMatch[1] || 'text',
        content: fallbackCodeMatch[2]
      });
      index += fallbackCodeMatch[0].length;
      continue;
    }

    const blockMathMatch1 = remaining.match(/^\$\$([\s\S]*?)\$\$([.,;!?]?)/);
    if (blockMathMatch1) {
      const mathContent = blockMathMatch1[1].trim() + (blockMathMatch1[2] ? " " + blockMathMatch1[2] : "");
      tokens.push({ type: 'block-math', content: mathContent });
      index += blockMathMatch1[0].length;
      continue;
    }
    const blockMathMatch2 = remaining.match(/^\\\[([\s\S]*?)\\\]([.,;!?]?)/);
    if (blockMathMatch2) {
      const mathContent = blockMathMatch2[1].trim() + (blockMathMatch2[2] ? " " + blockMathMatch2[2] : "");
      tokens.push({ type: 'block-math', content: mathContent });
      index += blockMathMatch2[0].length;
      continue;
    }

    const inlineMathMatch1 = remaining.match(/^\$([^\$\n]+?)\$/);
    if (inlineMathMatch1) {
      tokens.push({ type: 'inline-math', content: inlineMathMatch1[1].trim() });
      index += inlineMathMatch1[0].length;
      continue;
    }
    const inlineMathMatch2 = remaining.match(/^\\\(([\s\S]*?)\\\)/);
    if (inlineMathMatch2) {
      tokens.push({ type: 'inline-math', content: inlineMathMatch2[1].trim() });
      index += inlineMathMatch2[0].length;
      continue;
    }

    let nextSpecialIndex = -1;
    const delimiters = ["```", "$$", "\\[", "$", "\\("];
    for (const delim of delimiters) {
      const idx = remaining.indexOf(delim, 1);
      if (idx !== -1) {
        if (nextSpecialIndex === -1 || idx < nextSpecialIndex) {
          nextSpecialIndex = idx;
        }
      }
    }

    if (nextSpecialIndex === -1) {
      tokens.push({ type: 'text', content: remaining });
      break;
    } else {
      tokens.push({ type: 'text', content: remaining.substring(0, nextSpecialIndex) });
      index += nextSpecialIndex;
    }
  }

  return tokens;
}

export default function Chatbox({ messages, loading, onSendMessage }: ChatboxProps) {
  const [input, setInput] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    onSendMessage(input);
    setInput("");
  };

  const renderMessageContent = (content: string, isUser: boolean): React.JSX.Element[] => {
    const tokens = tokenize(content);
    return tokens.map((part, index) => {
      if (part.type === 'mermaid' || (part.type === 'code' && part.lang?.toLowerCase() === 'mermaid')) {
        return <MermaidDiagram key={index} chart={part.content} />;
      }
      if (part.type === 'code') {
        return <CodeBlock key={index} lang={part.lang || 'code'} code={part.content} />;
      }
      if (part.type === 'block-math') {
        return <LaTeXBlock key={index} math={part.content} />;
      }
      if (part.type === 'inline-math') {
        return <LaTeXInline key={index} math={part.content} />;
      }
      return <React.Fragment key={index}>{renderTextToken(part.content, isUser)}</React.Fragment>;
    });
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-white">
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.map((msg, index) => {
          const isUser = msg.role === 'user';
          return (
            <div
              key={index}
              className={`p-4 rounded-xl max-w-2xl shadow-sm ${isUser ? 'bg-indigo-600 text-white ml-auto' : 'bg-gray-100 text-gray-800'
                }`}
            >
              {renderMessageContent(msg.content, isUser)}

              {msg.source && msg.source !== "No Source" && msg.content.trim() !== "" && (
                <div className="mt-3 text-xs border-t border-gray-200 pt-2 flex justify-between items-center opacity-85">
                  <span className="font-semibold text-slate-600">📚 {msg.source}</span>
                  <span className="bg-gray-200 text-slate-700 px-2 py-0.5 rounded font-mono">Page: {msg.page}</span>
                </div>
              )}
            </div>
          );
        })}
        {loading && (
          <div className="flex items-center gap-3 p-4 rounded-xl max-w-md bg-slate-50 border border-indigo-100 shadow-sm my-2 text-slate-700 animate-fade-in">
            <div className="relative flex items-center justify-center w-7 h-7">
              <div className="absolute inset-0 rounded-full border-2 border-indigo-500 border-t-transparent animate-spin"></div>
              <div className="w-2 h-2 rounded-full bg-indigo-600"></div>
            </div>
            <div className="flex items-center gap-1.5 font-medium text-sm text-indigo-950">
              <span>Generating response</span>
              <span className="flex gap-1 ml-1">
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-bounce" style={{ animationDelay: '0ms' }}></span>
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-bounce" style={{ animationDelay: '150ms' }}></span>
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-600 animate-bounce" style={{ animationDelay: '300ms' }}></span>
              </span>
            </div>
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="p-4 border-t border-gray-200 flex gap-3 bg-white">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a data structures or algorithms question..."
          className="flex-1 border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:border-indigo-500 text-gray-800"
        />
        <button
          type="submit"
          disabled={loading}
          className="bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-3 rounded-lg font-medium transition disabled:opacity-50 cursor-pointer"
        >
          Send
        </button>
      </form>
    </div>
  );
}