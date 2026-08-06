import { useEffect, useRef, useState } from 'react';
import mermaid from 'mermaid';

// Initialize mermaid with valid configuration properties only
mermaid.initialize({
  startOnLoad: false,
  theme: 'dark',
  securityLevel: 'loose',
});

interface MermaidDiagramProps {
  chart: string;
}

export default function MermaidDiagram({ chart }: MermaidDiagramProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [svgContent, setSvgContent] = useState<string>('');
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;

    const renderChart = async () => {
      if (!chart) return;

      try {
        setErrorMessage(null);
        // Generate a unique ID for this render cycle
        const uniqueId = `mermaid-${Math.random().toString(36).substring(2, 9)}`;
        const sanitizedChart = chart
          .trim()
          .replace(/^`{1,3}(?:mermaid)?/i, '')
          .replace(/`{1,3}$/, '')
          .trim();
        
        // Render chart using Mermaid v10+ API
        const { svg } = await mermaid.render(uniqueId, sanitizedChart);
        
        if (isMounted) {
          setSvgContent(svg);
        }
      } catch (error: any) {
        console.error("Mermaid rendering error:", error);
        if (isMounted) {
          // Extract a clean error message if possible
          const cleanError = error?.message || "Invalid diagram syntax generated.";
          setErrorMessage(cleanError);
          setSvgContent('');
        }
      }
    };

    renderChart();

    return () => {
      isMounted = false;
      // Clean up any stray temporary DOM elements left by mermaid
      document.querySelectorAll('[id^="dmermaid-"]').forEach(el => el.remove());
    };
  }, [chart]);

  if (errorMessage) {
    return (
      <div className="my-4 p-4 rounded-xl bg-slate-900/80 border border-red-500/30 text-center">
        <p className="text-red-400 font-medium text-sm">⚠️ Diagram Syntax Error</p>
        <p className="text-slate-400 text-xs mt-1">{errorMessage}</p>
        <details className="mt-2 text-left text-xs text-slate-500 bg-slate-950 p-2 rounded overflow-x-auto">
          <summary className="cursor-pointer text-slate-400 font-mono">View raw chart source</summary>
          <pre className="mt-1 whitespace-pre-wrap">{chart}</pre>
        </details>
      </div>
    );
  }

  return (
    <div 
      ref={containerRef}
      dangerouslySetInnerHTML={{ __html: svgContent }} 
      className="flex justify-center my-4 overflow-x-auto bg-slate-900/60 p-4 rounded-xl border border-slate-700"
    />
  );
}