import { useEffect, useState } from "react";
import api from "../api/client";
import { Empty, Field, Loading, PageHeader, StatusBadge, useToast } from "../components/ui";
import { CalendarClock, Send } from "lucide-react";

const JOURS = [[1, "Lundi"], [2, "Mardi"], [3, "Mercredi"], [4, "Jeudi"], [5, "Vendredi"], [6, "Samedi"]];
const blankForm = { seance: "", raison: "", nouveau_jour: "", nouvelle_heure_debut: "", nouvelle_heure_fin: "", nouvelle_salle: "" };

export default function TeacherScheduleRequests() {
  const toast = useToast();
  const [sessions, setSessions] = useState([]);
  const [requests, setRequests] = useState([]);
  const [form, setForm] = useState(blankForm);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  async function refresh() {
    setLoading(true);
    try {
      const [scheduleResponse, requestResponse] = await Promise.all([
        api.get("/mon-emploi-du-temps/"),
        api.get("/demandes-changements-edt/", { params: { page_size: 100 } }),
      ]);
      setSessions(scheduleResponse.data);
      setRequests(requestResponse.data.results || requestResponse.data);
    } catch {
      toast.error("Impossible de charger votre emploi du temps.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { refresh(); }, []);

  async function submit(e) {
    e.preventDefault();
    if (!form.nouveau_jour && !form.nouvelle_salle && !(form.nouvelle_heure_debut && form.nouvelle_heure_fin)) {
      toast.error("Indiquez au moins un changement souhaité.");
      return;
    }
    setSaving(true);
    const data = { seance: Number(form.seance), raison: form.raison.trim() };
    if (form.nouveau_jour) data.nouveau_jour = Number(form.nouveau_jour);
    if (form.nouvelle_heure_debut && form.nouvelle_heure_fin) {
      data.nouvelle_heure_debut = form.nouvelle_heure_debut;
      data.nouvelle_heure_fin = form.nouvelle_heure_fin;
    }
    if (form.nouvelle_salle.trim()) data.nouvelle_salle = form.nouvelle_salle.trim();
    try {
      await api.post("/demandes-changements-edt/", data);
      setForm(blankForm);
      toast.success("Votre demande a été transmise à l’administration.");
      await refresh();
    } catch (err) {
      const detail = err.response?.data?.detail || err.response?.data?.raison || err.response?.data?.non_field_errors;
      toast.error(Array.isArray(detail) ? detail.join(" ") : detail || "L’envoi de la demande a échoué.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl">
      <PageHeader title="Demander un changement d’emploi du temps" subtitle="Expliquez l’imprévu et proposez un nouvel horaire, un jour ou une salle." />

      <form onSubmit={submit} className="card mb-7 grid gap-4 p-5 sm:grid-cols-2">
        <Field label="Séance concernée" className="sm:col-span-2">
          <select className="select" value={form.seance} onChange={(e) => setForm({ ...form, seance: e.target.value })} required>
            <option value="">Choisir une séance</option>
            {sessions.map((session) => <option key={session.id} value={session.id}>{session.jour_display} · {session.heure_debut?.slice(0, 5)}–{session.heure_fin?.slice(0, 5)} · {session.matiere_nom} · {session.filiere_nom}/{session.niveau_code}</option>)}
          </select>
          {sessions.length === 0 && <p className="mt-1 text-xs text-slate-500">Aucune séance ne vous est actuellement affectée.</p>}
        </Field>
        <Field label="Raison (maladie, imprévu, etc.)" className="sm:col-span-2">
          <textarea className="textarea" rows={3} value={form.raison} onChange={(e) => setForm({ ...form, raison: e.target.value })} required maxLength={2000} placeholder="Décrivez la situation pour que l’administration puisse l’examiner." />
        </Field>
        <Field label="Nouveau jour (facultatif)">
          <select className="select" value={form.nouveau_jour} onChange={(e) => setForm({ ...form, nouveau_jour: e.target.value })}>
            <option value="">Ne pas modifier</option>{JOURS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </Field>
        <Field label="Nouvelle salle (facultatif)">
          <input className="input" value={form.nouvelle_salle} onChange={(e) => setForm({ ...form, nouvelle_salle: e.target.value })} maxLength={50} placeholder="Ex. Salle B12" />
        </Field>
        <Field label="Nouvelle heure de début (facultatif)">
          <input type="time" className="input" value={form.nouvelle_heure_debut} onChange={(e) => setForm({ ...form, nouvelle_heure_debut: e.target.value })} />
        </Field>
        <Field label="Nouvelle heure de fin (facultatif)">
          <input type="time" className="input" value={form.nouvelle_heure_fin} onChange={(e) => setForm({ ...form, nouvelle_heure_fin: e.target.value })} />
        </Field>
        <div className="flex justify-end sm:col-span-2">
          <button className="btn-primary" disabled={saving || sessions.length === 0}><Send className="h-4 w-4" /> {saving ? "Envoi…" : "Envoyer la demande"}</button>
        </div>
      </form>

      <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-700"><CalendarClock className="h-4 w-4 text-brand-600" /> Suivi de mes demandes</h2>
      <div className="card overflow-hidden">
        {loading ? <Loading /> : requests.length === 0 ? <Empty message="Vous n’avez pas encore envoyé de demande." /> : (
          <div className="divide-y divide-slate-100">
            {requests.map((request) => (
              <article key={request.id} className="grid gap-3 p-4 sm:grid-cols-[1fr_auto] sm:items-start">
                <div>
                  <div className="font-semibold text-slate-800">{request.matiere_nom} · {request.jour_actuel_display} {request.seance_heure_debut?.slice(0, 5)}–{request.seance_heure_fin?.slice(0, 5)}</div>
                  <p className="mt-1 text-sm text-slate-600">Motif : {request.raison}</p>
                  <p className="mt-1 text-xs text-slate-500">Proposition : {request.nouveau_jour ? JOURS.find(([day]) => day === request.nouveau_jour)?.[1] : request.jour_actuel_display}{request.nouvelle_heure_debut ? ` · ${request.nouvelle_heure_debut.slice(0, 5)}–${request.nouvelle_heure_fin.slice(0, 5)}` : ""}{request.nouvelle_salle ? ` · ${request.nouvelle_salle}` : ""}</p>
                  {request.commentaire && <p className="mt-2 rounded-lg bg-brand-50 px-3 py-2 text-xs text-brand-900">Réponse : {request.commentaire}</p>}
                </div>
                <div className="flex items-center justify-between gap-3 sm:flex-col sm:items-end">
                  <span className="text-xs text-slate-400">{new Date(request.created_at).toLocaleDateString("fr-FR")}</span>
                  <StatusBadge value={request.statut} label={request.statut_display} />
                </div>
              </article>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
