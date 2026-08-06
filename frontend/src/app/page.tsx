import FileUploader from "@/components/FileUploader";

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 py-12 px-4 selection:bg-violet-500 selection:text-white">
      <div className="max-w-4xl mx-auto text-center mb-12">
        <span className="text-xs font-bold uppercase tracking-widest bg-violet-950 text-violet-400 border border-violet-800 px-3 py-1 rounded-full">
          AI & Vector Database Showcase
        </span>
        <h1 className="text-4xl font-extrabold tracking-tight mt-4 sm:text-5xl text-white">
          SaaS de Auditoría de Contratos Legales
        </h1>
        <p className="mt-3 text-lg text-slate-400 max-w-xl mx-auto">
          Extracción semántica de cláusulas críticas mediante arquitectura RAG con FastAPI, PostgreSQL <code className="text-violet-400 font-mono">pgvector</code> y Next.js.
        </p>
      </div>

      <FileUploader />
    </main>
  );
}
