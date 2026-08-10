"use client";

import { useState } from "react";
import { useTranslations } from "next-intl"; // 1. Importar el hook de traducción

export default function FileUploader() {
  const t = useTranslations("Dashboard"); // 2. Inicializar el nodo del JSON

  const [file, setFile] = useState<File | null>(null);
  const [documentId, setDocumentId] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [question, setQuestion] = useState("");
  const [analysis, setAnalysis] = useState<any>(null);

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    const formData = new FormData();
    formData.append("file", file);

    const backendUrl = "http://localhost:8000";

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

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!documentId || question.trim() === "") return;
    setLoading(true);
    setAnalysis(null);

    const backendUrl = "http://localhost:8000";

    try {
      const res = await fetch(`${backendUrl}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          document_id: Number(documentId),
          question: question.trim()
        }),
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
      {/* 3. Sección de Carga Traducida */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-md">
        <h2 className="text-xl font-bold mb-4 text-white">{t("uploadTitle")}</h2>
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
            {loading && !documentId ? t("processing") : t("uploadButton")}
          </button>
        </div>
        {documentId && (
          <p className="text-emerald-400 text-sm mt-3 font-medium">
            ✅ {t("uploadSuccess")} {documentId}
          </p>
        )}
      </div>

      {/* 4. Sección de Auditoría Traducida */}
      {documentId && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-md transition-all">
          <h2 className="text-xl font-bold mb-4 text-white">{t("analyzeTitle")}</h2>
          <form onSubmit={handleAnalyze} className="space-y-4">
            <input
              type="text"
              placeholder={t("placeholder")}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded-md px-4 py-3 text-white focus:outline-none focus:border-violet-600"
            />
            <button
              type="submit"
              disabled={loading || !question}
              className="w-full bg-violet-600 hover:bg-violet-700 text-white font-semibold py-3 rounded-md transition-colors disabled:bg-slate-800"
            >
              {loading ? t("analyzing") : t("analyzeButton")}
            </button>
          </form>

          {/* Renderizado de la Respuesta */}
          {analysis && (
            <div className="mt-6 border-t border-slate-800 pt-6 space-y-4">
              <div className="flex justify-between items-center">
                <h3 className="text-lg font-semibold text-white">{t("result")}</h3>
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold ${
                    analysis.risk_level === "ALTO"
                      ? "bg-red-950 text-red-400 border border-red-800"
                      : analysis.risk_level === "MEDIO"
                      ? "bg-amber-950 text-amber-400 border border-amber-800"
                      : "bg-emerald-950 text-emerald-400 border border-emerald-800"
                  }`}
                >
                  {t("risk")} {analysis.risk_level}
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
