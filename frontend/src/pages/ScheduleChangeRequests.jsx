import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import api from "../api/client";
import { Empty, Field, Loading, PageHeader, StatusBadge, useToast } from "../components/ui";
import { CalendarClock, Check, X } from "lucide-react";

const JOURS = [[1, "Lundi"], [2, "Mardi"], [3, "Mercredi"], [4, "Jeudi"], [5, "Vendredi"], [6, "Samedi"]];

export default function ScheduleChangeRequests() {
  const [searchParams] = useSearchParams();
  const toast = useToast();
  const [requests, setRequests] = useState([]);
  const [filter, setFilter] = useState("EN_ATTENTE");
  const [comments, setComments] = useState({});
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const focusId = searchParams.get("demande");

  async function refresh() {
    setLoading(true);
    try {
      const { data } = await api.get("/demandes-changements-edt/", { params: { page_size: 100, ...(filter ? { statut: filter } : {}) } });
      setRequests(data.results || data);
    } catch {
      toast.error("Impossible de charger les demandes de changement d’EDT.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { refresh(); }, [filter]);

  useEffect(() => {
    if (!loading && focusId) document.getElementById(`schedule-request-${focusId}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
  }, [focusId, loading, requests]);

  async function review(item, statut) {
    setBusyId(item.id);
    try {
      await api.post(`/demandes-changements-edt/${item.id}/review/`, { statut, commentaire: comments[item.id] || "" });
      toast.success(statut === "APPROUVEE" ? "Demande approuvée et séance mise à jour." : "Demande refusée.");
      await refresh();
    } catch (err) {
      toast.error(err.response?.data?.detail || "Impossible de traiter cette demande.");
    } finally {
      setBusyId(null);
    }
  }

  function proposal(item) {
    const day = item.nouveau_jour ? JOURS.find(([value]) => value === item.nouveau_jour)?.[1] : item.jour_actuel_display;
    const time = item.nouvelle_heure_debut ? `${item.nouvelle_heure_debut.slice(0, 5)}–${item.nouvelle_heure_fin.slice(0, 5)}` : `${item.seance_heure_debut.slice(0, 5)}–${item.seance_heure_fin.slice(0, 5)}`;
    const room = item.nouvelle_salle || item.seance_salle || "Salle inchangée";
    return `${day} · ${time} · ${room}`;
  }

  return (
    <div className="mx-auto max-w-5xl">
      <PageHeader title="Demandes de changement d’EDT" subtitle="Examinez les motifs et approuvez ou refusez les propositions des enseignants."
        actions={<select className="select w-44" value={filter} onChange={(e) => setFilter(e.target.value)}><option value="EN_ATTENTE">En attente</option><option value="APPROUVEE">Approuvées</option><option value="REFUSEE">Refusées</option><option value="">Toutes</option></select>} />

      <div className="space-y-3">
        {loading ? <div className="card"><Loading /></div> : requests.length === 0 ? <div className="card"><Empty message="Aucune demande pour ce filtre." /></div> : requests.map((item) => (
          <article id={`schedule-request-${item.id}`} key={item.id} className={`card p-5 ${String(item.id) === focusId ? "border-brand-400 ring-2 ring-brand-100" : ""}`}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <div className="flex items-center gap-2 font-semibold text-slate-800"><CalendarClock className="h-4 w-4 text-brand-600" />{item.enseignant_nom} · {item.matiere_nom}</div>
                <div className="mt-1 text-sm text-slate-500">Séance actuelle : {item.jour_actuel_display} · {item.seance_heure_debut?.slice(0, 5)}–{item.seance_heure_fin?.slice(0, 5)}{item.seance_salle ? ` · ${item.seance_salle}` : ""}</div>
              </div>
              <StatusBadge value={item.statut} label={item.statut_display} />
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <div className="rounded-xl bg-amber-50/80 p-3">
                <div className="text-[11px] font-bold uppercase tracking-wide text-amber-800">Motif</div>
                <p className="mt-1 whitespace-pre-wrap text-sm text-slate-700">{item.raison}</p>
              </div>
              <div className="rounded-xl bg-brand-50 p-3">
                <div className="text-[11px] font-bold uppercase tracking-wide text-brand-800">Proposition</div>
                <p className="mt-1 text-sm font-medium text-brand-900">{proposal(item)}</p>
              </div>
            </div>
            {item.statut === "EN_ATTENTE" ? (
              <div className="mt-4 flex flex-col gap-3 border-t border-slate-100 pt-4 sm:flex-row sm:items-end">
                <Field label="Commentaire à l’enseignant (facultatif)" className="flex-1">
                  <input className="input" value={comments[item.id] || ""} onChange={(e) => setComments({ ...comments, [item.id]: e.target.value })} maxLength={2000} placeholder="Précision ou motif du refus" />
                </Field>
                <div className="flex gap-2">
                  <button className="btn-primary" disabled={busyId === item.id} onClick={() => review(item, "APPROUVEE")}><Check className="h-4 w-4" /> Approuver</button>
                  <button className="btn-light !text-red-700" disabled={busyId === item.id} onClick={() => review(item, "REFUSEE")}><X className="h-4 w-4" /> Refuser</button>
                </div>
              </div>
            ) : item.commentaire && <p className="mt-3 text-sm text-slate-500">Commentaire : {item.commentaire}</p>}
            <p className="mt-3 text-right text-xs text-slate-400">Reçue le {new Date(item.created_at).toLocaleString("fr-FR")}</p>
          </article>
        ))}
      </div>
    </div>
  );
}
