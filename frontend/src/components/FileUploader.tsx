
"use client";

import { useState } from "react";

export default function FileUploader() {
  const [file, setFile] = useState<File | null>(null);
  const [documentId, setDocumentId] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [question, setQuestion] = useState("");
  const [analysis, setAnalysis] = useState<any>(null);

  // 1. Enviar el PDF al backend de FastAPI
  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    const formData = new FormData();
    formData.append("file", file);

    // CORRECCIÓN: Usar la variable de entorno que Docker inyecta automáticamente.
    // Si por algún motivo no se detecta, apuntamos a la IP interna de la red de Docker (http://web:8000)
    const backendUrl = process.env.NEXT_PUBLIC_API_URL || "http://web:8000";

    try {
      const res = await fetch(`${backendUrl}/upload`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (res.ok) setDocumentId(data.document_id);
    } catch (err) {
      console.error("Error al subir archivo", err);
    } finally {
      setLoading(false);
    }
  };

  // 2. Enviar la pregunta sobre el documento indexado
  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();

    // MENSAJE DE CONTROL: Abre la consola del navegador (F12) para ver si este texto aparece
    console.log("Formulario enviado. ID Documento:", documentId, "Pregunta:", question);

    // CORRECCIÓN: Si no hay ID de documento o la pregunta está vacía, no hace nada.
    // Usamos .trim() correctamente sin la negación confusa.
    if (!documentId || question.trim() === "") {
      console.warn("Validación fallida: Falta el documentId o la pregunta está vacía.");
      return;
    }

    setLoading(true);
    setAnalysis(null); // Limpiamos análisis anteriores

    // Si estás dentro de Docker, usa 'http://localhost:8000' si la petición va desde el navegador del usuario,
    // o 'http://web:8000' si Next.js la procesa por detrás. Para asegurar el tiro en el navegador,
    // usamos una URL estricta de localhost que el navegador del usuario sí sabe resolver.
    const backendUrl = process.env.NEXT_PUBLIC_API_URL || "http://web:8000";

    try {
      const res = await fetch(`${backendUrl}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ document_id: documentId, question }),
      });
      const data = await res.json();
      if (res.ok) setAnalysis(data.analysis);
    } catch (err) {
      console.error("Error en el análisis", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8 max-w-4xl mx-auto p-6">
      {/* Sección de Carga */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-md">
        <h2 className="text-xl font-bold mb-4 text-white">1. Carga tu Contrato Legal (PDF)</h2>
        <div className="flex gap-4 items-center">
          <input
            type="file"
            accept=".pdf"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="block w-full text-sm text-slate-400 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-violet-600 file:text-white hover:file:bg-violet-700"
          />
          <button
            onClick={handleUpload}
            disabled={!file || loading}
            className="bg-violet-600 hover:bg-violet-700 text-white font-medium px-6 py-2 rounded-md disabled:bg-slate-800 disabled:text-slate-500 transition-colors"
          >
            {loading && !documentId ? "Procesando..." : "Indexar Contrato"}
          </button>
        </div>
        {documentId && (
          <p className="text-emerald-400 text-sm mt-3 font-medium">
            ✅ Contrato indexado con éxito en pgvector. ID: {documentId}
          </p>
        )}
      </div>

      {/* Sección de Auditoría e IA */}
      {documentId && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-md transition-all">
          <h2 className="text-xl font-bold mb-4 text-white">2. Auditar Cláusulas con Inteligencia Artificial</h2>
          <form onSubmit={handleAnalyze} className="space-y-4">
            <input
              type="text"
              placeholder="Ej: ¿Cuáles son las penalizaciones por rescisión anticipada?"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded-md px-4 py-3 text-white focus:outline-none focus:border-violet-600"
            />
            <button
              type="submit"
              disabled={loading || !question}
              className="w-full bg-violet-600 hover:bg-violet-700 text-white font-semibold py-3 rounded-md transition-colors disabled:bg-slate-800"
            >
              {loading ? "Analizando Contexto Vectorial..." : "Ejecutar Auditoría Jurídica"}
            </button>
          </form>

          {/* Renderizado de la Respuesta JSON Estructurada */}
          {analysis && (
            <div className="mt-6 border-t border-slate-800 pt-6 space-y-4">
              <div className="flex justify-between items-center">
                <h3 className="text-lg font-semibold text-white">Resultado del Análisis</h3>
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold ${
                    analysis.risk_level === "ALTO"
                      ? "bg-red-950 text-red-400 border border-red-800"
                      : analysis.risk_level === "MEDIO"
                      ? "bg-amber-950 text-amber-400 border border-amber-800"
                      : "bg-emerald-950 text-emerald-400 border border-emerald-800"
                  }`}
                >
                  RIESGO {analysis.risk_level}
                </span>
              </div>
              <div className="bg-slate-950 rounded-lg p-4 border border-slate-800">
                <p className="text-slate-300 leading-relaxed">{analysis.summary}</p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
