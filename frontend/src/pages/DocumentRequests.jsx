import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import api from "../api/client";
import CrudResource from "../components/CrudResource";
import { StatusBadge, useToast } from "../components/ui";
import { useRefData } from "../data/RefDataContext";
import { Check, X, FilePlus2 } from "lucide-react";

export default function DocumentRequests() {
  const { enums } = useRefData();
  const toast = useToast();
  const nav = useNavigate();
  const [searchParams] = useSearchParams();
  const [students, setStudents] = useState([]);

  useEffect(() => {
    api.get("/etudiants/", { params: { page_size: 500 } }).then(({ data }) =>
      setStudents((data.results || data).map((s) => ({ value: s.id, label: `${s.full_name} (${s.matricule})` })))
    );
  }, []);

  async function setStatus(row, refresh, statut) {
    await api.post(`/demandes-documents/${row.id}/set_status/`, { statut });
    toast.success("Statut mis à jour."); refresh();
  }

  async function approveAndGenerate(row) {
    try {
      await api.post(`/demandes-documents/${row.id}/set_status/`, { statut: "VALIDEE" });
      nav(`/documents/generer/${row.student}?type=${row.type_document}&demande=${row.id}`);
    } catch {
      toast.error("Impossible d’approuver cette demande.");
    }
  }

  function generate(row) {
    nav(`/documents/generer/${row.student}?type=${row.type_document}&demande=${row.id}`);
  }

  return (
    <CrudResource
      endpoint="/demandes-documents/"
      title="Demandes de documents"
      canWrite
      searchable={false}
      filters={[{ name: "statut", label: "Tous les statuts", options: [
        { value: "EN_ATTENTE", label: "En attente" }, { value: "VALIDEE", label: "Validée" }, { value: "REFUSEE", label: "Refusée" },
      ] }]}
      highlightRowId={searchParams.get("demande")}
      columns={[
        { key: "student_nom", label: "Étudiant", render: (r) => <div><div className="font-medium">{r.student_nom}</div><div className="text-xs text-slate-400">{r.student_matricule}</div></div> },
        { key: "type_display", label: "Type" },
        { key: "motif", label: "Motif", render: (r) => r.motif || "—" },
        { key: "created_at", label: "Date", render: (r) => new Date(r.created_at).toLocaleDateString("fr-FR") },
        { key: "statut", label: "Statut", render: (r) => <StatusBadge value={r.statut} label={r.statut_display} /> },
      ]}
      rowActions={(row, refresh) => (
        <>
          {row.statut === "EN_ATTENTE" && <button className="btn-primary btn-sm" title="Approuver puis préparer le document" onClick={() => approveAndGenerate(row)}><Check className="h-4 w-4" /><span className="hidden xl:inline">Approuver · Générer</span></button>}
          {row.statut === "VALIDEE" && <button className="btn-ghost btn-sm text-brand-600" title="Générer le document" onClick={() => generate(row)}><FilePlus2 className="h-4 w-4" /></button>}
          {row.statut === "EN_ATTENTE" && <button className="btn-ghost btn-sm text-red-500" title="Refuser" onClick={() => setStatus(row, refresh, "REFUSEE")}><X className="h-4 w-4" /></button>}
        </>
      )}
      fields={[
        { name: "student", label: "Étudiant", type: "select", options: students, required: true, full: true },
        { name: "type_document", label: "Type de document", type: "select", options: enums.document_types || [], required: true },
        { name: "motif", label: "Motif", full: true },
      ]}
      defaultValues={{ type_document: "ATTESTATION" }}
    />
  );
}
