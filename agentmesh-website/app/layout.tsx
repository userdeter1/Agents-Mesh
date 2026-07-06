import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AgentMesh | The Self-Hosted AI Agent Fleet Manager",
  description: "A powerful, framework-agnostic hub to orchestrate, monitor, and interact with multiple AI agents in real-time.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased selection:bg-brand-500 selection:text-white">
        <div className="flex min-h-screen flex-col">
          <header className="sticky top-0 z-50 w-full border-b border-surface-700/50 bg-surface-950/80 backdrop-blur-md">
            <div className="container mx-auto flex h-16 items-center justify-between px-4 sm:px-6 lg:px-8">
              <a href="/" className="flex items-center gap-2 transition-opacity hover:opacity-80">
                <img src="/logo.png" alt="AgentMesh Logo" className="h-8 w-8 object-contain" />
                <span className="text-xl font-bold tracking-tight text-surface-50">AgentMesh</span>
              </a>
              <nav className="flex items-center gap-6 text-sm font-medium">
                <a href="/#features" className="text-surface-300 transition-colors hover:text-surface-50">Features</a>
                <a href="/#frameworks" className="text-surface-300 transition-colors hover:text-surface-50">Frameworks</a>
                <a href="/docs" className="text-surface-300 transition-colors hover:text-surface-50">Documentation</a>
                <a
                  href="https://github.com/userdeter1/Agents-Mesh"
                  target="_blank"
                  rel="noreferrer"
                  className="rounded-full bg-surface-800 px-4 py-2 text-surface-50 transition-colors hover:bg-surface-700 border border-surface-700/50"
                >
                  GitHub
                </a>
              </nav>
            </div>
          </header>
          <main className="flex-1">{children}</main>
          <footer className="border-t border-surface-800 bg-surface-950 py-8">
            <div className="container mx-auto px-4 text-center text-sm text-surface-400">
              <p>© {new Date().getFullYear()} AgentMesh. Open source AI infrastructure.</p>
              <div className="mt-4 flex flex-wrap items-center justify-center gap-4 text-surface-500">
                <a href="https://github.com/userdeter1" target="_blank" rel="noreferrer" className="flex items-center gap-1 text-brand-400 hover:text-brand-300 transition-colors">
                  <svg className="h-4 w-4" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.477 2 2 6.477 2 12c0 4.42 2.865 8.166 6.839 9.489.5.092.682-.217.682-.482 0-.237-.008-.866-.013-1.7-2.782.603-3.369-1.34-3.369-1.34-.454-1.156-1.11-1.462-1.11-1.462-.908-.62.069-.608.069-.608 1.003.07 1.531 1.03 1.531 1.03.892 1.529 2.341 1.087 2.91.831.092-.646.35-1.086.636-1.336-2.22-.253-4.555-1.11-4.555-4.943 0-1.091.39-1.984 1.029-2.683-.103-.253-.446-1.27.098-2.647 0 0 .84-.269 2.75 1.025A9.578 9.578 0 0112 6.836c.85.004 1.705.114 2.504.336 1.909-1.294 2.747-1.025 2.747-1.025.546 1.379.203 2.394.1 2.647.64.699 1.028 1.592 1.028 2.683 0 3.842-2.339 4.687-4.566 4.935.359.309.678.919.678 1.852 0 1.336-.012 2.415-.012 2.743 0 .267.18.578.688.48C19.138 20.161 22 16.418 22 12c0-5.523-4.477-10-10-10z"/></svg>
                  @userdeter1
                </a>
                <span>&</span>
                <a href="https://github.com/Urfavcurlygirl" target="_blank" rel="noreferrer" className="flex items-center gap-1 text-accent-400 hover:text-accent-300 transition-colors">
                  <svg className="h-4 w-4" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.477 2 2 6.477 2 12c0 4.42 2.865 8.166 6.839 9.489.5.092.682-.217.682-.482 0-.237-.008-.866-.013-1.7-2.782.603-3.369-1.34-3.369-1.34-.454-1.156-1.11-1.462-1.11-1.462-.908-.62.069-.608.069-.608 1.003.07 1.531 1.03 1.531 1.03.892 1.529 2.341 1.087 2.91.831.092-.646.35-1.086.636-1.336-2.22-.253-4.555-1.11-4.555-4.943 0-1.091.39-1.984 1.029-2.683-.103-.253-.446-1.27.098-2.647 0 0 .84-.269 2.75 1.025A9.578 9.578 0 0112 6.836c.85.004 1.705.114 2.504.336 1.909-1.294 2.747-1.025 2.747-1.025.546 1.379.203 2.394.1 2.647.64.699 1.028 1.592 1.028 2.683 0 3.842-2.339 4.687-4.566 4.935.359.309.678.919.678 1.852 0 1.336-.012 2.415-.012 2.743 0 .267.18.578.688.48C19.138 20.161 22 16.418 22 12c0-5.523-4.477-10-10-10z"/></svg>
                  @Urfavcurlygirl
                </a>
              </div>
            </div>
          </footer>
        </div>
      </body>
    </html>
  );
}
