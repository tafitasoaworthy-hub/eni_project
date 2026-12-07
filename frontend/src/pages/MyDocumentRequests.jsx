import { useCallback, useEffect, useState } from "react";
import api from "../api/client";
import { openDocumentPdf } from "../api/pdf";
import { Empty, Field, Loading, PageHeader, StatusBadge, useToast } from "../components/ui";
import { useRefData } from "../data/RefDataContext";
import { Download, FilePlus2, Send } from "lucide-react";

export default function MyDocumentRequests() {
  const { enums } = useRefData();
  const toast = useToast();
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [type, setType] = useState("ATTESTATION");
  const [motif, setMotif] = useState("");

  const refresh = useCallback(() => {
    setLoading(true);
    api.get("/demandes-documents/", { params: { page_size: 100 } })
      .then(({ data }) => setRequests(data.results || data))
      .catch(() => setRequests([]))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { refresh(); }, [refresh]);

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await api.post("/demandes-documents/", { type_document: type, motif });
      setMotif("");
      toast.success("Votre demande a été envoyée à l’administration.");
      refresh();
    } catch (err) {
      toast.error(err.response?.data?.detail || "L’envoi de la demande a échoué.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl">
      <PageHeader title="Mes demandes de documents" subtitle="Demandez un document et suivez son traitement." />

      <form onSubmit={submit} className="card mb-6 grid gap-4 p-5 sm:grid-cols-[1fr_1.4fr_auto] sm:items-end">
        <Field label="Document souhaité">
          <select className="select" value={type} onChange={(e) => setType(e.target.value)} required>
            {(enums.document_types || []).filter((item) => ["ATTESTATION", "CERTIFICAT", "FICHE"].includes(item.value))
              .map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
          </select>
        </Field>
        <Field label="Motif ou précision (facultatif)">
          <input className="input" value={motif} onChange={(e) => setMotif(e.target.value)} maxLength={255} placeholder="Ex. dossier de bourse" />
        </Field>
        <button className="btn-primary" disabled={saving}>
          <Send className="h-4 w-4" /> {saving ? "Envoi…" : "Envoyer la demande"}
        </button>
      </form>

      <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-700">
        <FilePlus2 className="h-4 w-4 text-brand-600" /> Historique de mes demandes
      </div>
      <div className="card overflow-hidden">
        {loading ? <Loading /> : requests.length === 0 ? <Empty message="Vous n’avez pas encore envoyé de demande." /> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead><tr className="border-b border-slate-100 bg-brand-50/70 text-left text-xs uppercase tracking-wide text-slate-500">
                <th className="px-4 py-3">Document</th><th className="px-4 py-3">Motif</th><th className="px-4 py-3">Date</th><th className="px-4 py-3">Statut</th><th className="px-4 py-3 text-right">Document final</th>
              </tr></thead>
              <tbody>
                {requests.map((request) => (
                  <tr key={request.id} className="border-b border-slate-50 last:border-0 hover:bg-brand-50/40">
                    <td className="px-4 py-3 font-medium">{request.type_display}</td>
                    <td className="px-4 py-3 text-slate-600">{request.motif || request.commentaire || "—"}</td>
                    <td className="px-4 py-3 text-slate-500">{new Date(request.created_at).toLocaleDateString("fr-FR")}</td>
                    <td className="px-4 py-3"><StatusBadge value={request.statut} label={request.statut_display} /></td>
                    <td className="px-4 py-3 text-right">
                      {request.document_id ? <button className="btn-outline btn-sm" onClick={() => openDocumentPdf(request.document_id)}><Download className="h-4 w-4" /> Télécharger</button> : <span className="text-xs text-slate-400">{request.statut === "VALIDEE" ? "En préparation" : "—"}</span>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
