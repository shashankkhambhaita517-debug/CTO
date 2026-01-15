import SilentSpeech from '@/components/SilentSpeech';

export default function Home() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-zinc-50 font-sans dark:bg-black p-4 md:p-24">
      <header className="mb-12 text-center">
        <h1 className="text-4xl font-extrabold tracking-tight text-zinc-900 dark:text-zinc-50 mb-4">
          AlterEgo Multilingual Prototype
        </h1>
        <p className="text-zinc-500 dark:text-zinc-400 max-w-xl mx-auto">
          A silent speech interface using peripheral neural signals. Supports subvocalized speech detection in English and Hindi.
        </p>
      </header>

      <main className="w-full flex justify-center">
        <SilentSpeech />
      </main>

      <footer className="mt-16 text-center space-y-4">
        <div className="flex gap-4 justify-center">
          <a 
            href="/docs/alterego-prototype.md" 
            className="text-blue-600 hover:underline text-sm font-medium"
            target="_blank"
          >
            Hardware Specs & 3D Model Guide
          </a>
          <span className="text-zinc-300">|</span>
          <a 
            href="https://www.media.mit.edu/projects/alterego/overview/" 
            className="text-zinc-500 hover:underline text-sm"
            target="_blank"
            rel="noopener noreferrer"
          >
            Original MIT Project
          </a>
        </div>
        <p className="text-zinc-400 text-xs">
          Built for prototyping sEMG-to-Speech conversion in multiple languages.
        </p>
      </footer>
    </div>
  );
}
