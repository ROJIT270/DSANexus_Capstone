import { useEffect, useRef } from "react";

export const MatrixBackground = () => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animationFrameId: number;

    const resizeCanvas = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };

    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);

    // Characters for Sci-Fi / Matrix Digital Rain
    const chars = "01010101BINARYTREE_DSA_GRAPH_SEARCH_SORT_LOGN_1010101";
    const fontSize = 14;
    const columns = Math.max(1, Math.floor(canvas.width / fontSize));

    // Drops array tracking Y coordinate for each column
    const drops: number[] = new Array(columns).fill(1).map(() => Math.floor(Math.random() * -50));

    const draw = () => {
      // Translucent dark background for smooth trail effect
      ctx.fillStyle = "rgba(11, 15, 25, 0.15)";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.font = `${fontSize}px monospace`;

      for (let i = 0; i < drops.length; i++) {
        const text = chars.charAt(Math.floor(Math.random() * chars.length));
        
        // Dynamic Sci-Fi neon colors
        const rand = Math.random();
        if (rand > 0.96) {
          ctx.fillStyle = "#38bdf8"; // Cyan lead
        } else if (rand > 0.85) {
          ctx.fillStyle = "#a855f7"; // Neon Purple
        } else {
          ctx.fillStyle = "rgba(34, 197, 94, 0.7)"; // Emerald Matrix Green
        }

        ctx.fillText(text, i * fontSize, drops[i] * fontSize);

        if (drops[i] * fontSize > canvas.height && Math.random() > 0.975) {
          drops[i] = 0;
        }

        drops[i]++;
      }

      animationFrameId = requestAnimationFrame(draw);
    };

    draw();

    return () => {
      window.removeEventListener("resize", resizeCanvas);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 pointer-events-none z-0 opacity-45"
    />
  );
};
