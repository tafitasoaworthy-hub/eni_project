import { useEffect, useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { useRefData } from "../data/RefDataContext";
import {
  LayoutDashboard, GraduationCap, Users, FileSignature, CalendarDays,
  Network, FolderTree, BookOpen, Layers, CalendarCheck, Inbox, FilePen,
  FileText, FilePlus2, Bot, Search, PenTool, LineChart, UsersRound, ClipboardList,
  LogOut, Menu, UserCircle, KeyRound, CalendarRange, Bell, CalendarClock,
} from "lucide-react";
import api from "../api/client";

function Item({ to, icon: Icon, label, end }) {
  return (
    <NavLink
      to={to}
      end={end}
      className={({ isActive }) =>
        `flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
          isActive ? "border-l-2 border-brand-300 bg-brand-700/35 text-white" : "text-[#c4d2c8] hover:bg-white/10 hover:text-white"
        }`
      }
    >
      <Icon className="h-[18px] w-[18px]" /> {label}
    </NavLink>
  );
}

function Section({ title }) {
  return <div className="px-3 pt-5 pb-1.5 text-[10px] font-bold uppercase tracking-[0.16em] text-brand-200/70">{title}</div>;
}

function NotificationBell() {
  const nav = useNavigate();
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState([]);
  const [count, setCount] = useState(0);

  useEffect(() => {
    let active = true;
    async function load() {
      const [documents, schedule] = await Promise.allSettled([
        api.get("/demandes-documents/", { params: { statut: "EN_ATTENTE", page_size: 5 } }),
        api.get("/demandes-changements-edt/", { params: { statut: "EN_ATTENTE", page_size: 5 } }),
      ]);
      if (!active) return;
      const docData = documents.status === "fulfilled" ? documents.value.data : { results: [], count: 0 };
      const scheduleData = schedule.status === "fulfilled" ? schedule.value.data : { results: [], count: 0 };
      const docRows = docData.results || docData;
      const scheduleRows = scheduleData.results || scheduleData;
      setCount((docData.count ?? docRows.length) + (scheduleData.count ?? scheduleRows.length));
      setItems([
        ...docRows.map((item) => ({ id: item.id, key: `doc-${item.id}`, kind: "Document", title: `${item.type_display} · ${item.student_nom}`, detail: item.motif || "Nouvelle demande d’étudiant", date: item.created_at, to: `/demandes?demande=${item.id}`, icon: FileText })),
        ...scheduleRows.map((item) => ({ id: item.id, key: `edt-${item.id}`, kind: "Emploi du temps", title: `${item.enseignant_nom} · ${item.matiere_nom}`, detail: item.raison, date: item.created_at, to: `/demandes-edt?demande=${item.id}`, icon: CalendarClock })),
      ].sort((a, b) => new Date(b.date) - new Date(a.date)).slice(0, 8));
    }
    load();
    const timer = window.setInterval(load, 60000);
    return () => { active = false; window.clearInterval(timer); };
  }, []);

  return (
    <div className="relative">
      <button aria-label={`${count} demande(s) en attente`} onClick={() => setOpen((value) => !value)} className="relative rounded-xl p-2.5 text-slate-600 transition hover:bg-brand-50 hover:text-brand-800">
        <Bell className="h-5 w-5" />
        {count > 0 && <span className="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-red-600 px-1 text-[10px] font-bold text-white">{count > 99 ? "99+" : count}</span>}
      </button>
      {open && <>
        <button aria-label="Fermer les notifications" className="fixed inset-0 z-40 cursor-default" onClick={() => setOpen(false)} />
        <div className="absolute right-0 z-50 mt-3 w-[min(23rem,calc(100vw-2rem))] overflow-hidden rounded-2xl border border-brand-100 bg-white shadow-soft">
          <div className="flex items-center justify-between border-b border-slate-100 px-4 py-3">
            <div><h2 className="text-sm font-bold text-slate-800">Demandes à traiter</h2><p className="text-xs text-slate-500">{count} en attente</p></div>
            <Bell className="h-4 w-4 text-brand-600" />
          </div>
          <div className="max-h-[min(65vh,28rem)] overflow-y-auto">
            {items.length === 0 ? <p className="px-4 py-8 text-center text-sm text-slate-500">Aucune demande en attente.</p> : items.map((item) => {
              const Icon = item.icon;
              return <button key={item.key} onClick={() => { setOpen(false); nav(item.to); }} className="flex w-full gap-3 border-b border-slate-50 px-4 py-3 text-left transition last:border-0 hover:bg-brand-50/70">
                <span className="mt-0.5 flex h-9 w-9 flex-none items-center justify-center rounded-xl bg-brand-100 text-brand-700"><Icon className="h-4 w-4" /></span>
                <span className="min-w-0"><span className="block text-[10px] font-bold uppercase tracking-wide text-brand-700">{item.kind}</span><span className="block truncate text-sm font-semibold text-slate-800">{item.title}</span><span className="mt-0.5 block line-clamp-2 text-xs text-slate-500">{item.detail}</span></span>
              </button>;
            })}
          </div>
          <div className="border-t border-slate-100 bg-brand-50/50 px-4 py-2 text-[11px] text-slate-500">Actualisation automatique chaque minute</div>
        </div>
      </>}
    </div>
  );
}

export default function Layout() {
  const { user, logout, roles } = useAuth();
  const { anneeCourante, enums } = useRefData();
  const nav = useNavigate();
  const [open, setOpen] = useState(false);
  const [menu, setMenu] = useState(false);

  const initials = (user?.full_name || user?.username || "?")
    .split(" ").map((s) => s[0]).slice(0, 2).join("").toUpperCase();

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-64 overflow-y-auto bg-ink transition-transform md:static md:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center gap-3 border-b border-white/10 bg-gradient-to-r from-brand-900/60 to-transparent px-4 py-5">
          <img src="/logo.jpg" alt="logo" className="h-10 w-10 rounded-lg bg-white object-cover" />
          <div className="leading-tight">
            <div className="font-bold text-white">Université ENI</div>
            <div className="text-[11px] text-slate-400">Gestion Universitaire</div>
          </div>
        </div>

        <nav className="px-2 pb-8">
          <div className="pt-3" />
          <Item to="/" end icon={LayoutDashboard} label="Tableau de bord" />

          {(roles.isEtudiant || roles.isEnseignant) && (
            <Item to="/mon-emploi-du-temps" icon={CalendarDays} label="Mon emploi du temps" />
          )}

          {roles.isEtudiant && <Item to="/mes-demandes-documents" icon={FilePlus2} label="Mes demandes de documents" />}
          {roles.isEnseignant && <Item to="/demandes-changement-edt" icon={CalendarClock} label="Demander un changement EDT" />}

          {roles.isStaff && (
            <>
              <Section title="Scolarité" />
              <Item to="/etudiants" icon={GraduationCap} label="Étudiants" />
              <Item to="/enseignants" icon={Users} label="Enseignants" />
              <Item to="/inscriptions" icon={FileSignature} label="Inscriptions" />
              <Item to="/emplois-du-temps" icon={CalendarDays} label="Emplois du temps" />
              {roles.isAdmin && <Item to="/demandes-edt" icon={CalendarClock} label="Demandes de changement EDT" />}

              <Section title="Organisation" />
              <Item to="/departements" icon={Network} label="Départements" />
              <Item to="/filieres" icon={FolderTree} label="Filières" />
              <Item to="/matieres" icon={BookOpen} label="Matières" />
              {roles.isAdmin && <Item to="/niveaux" icon={Layers} label="Niveaux" />}
              {roles.isAdmin && <Item to="/annees" icon={CalendarCheck} label="Années univ." />}

              <Section title="Documents" />
              <Item to="/demandes" icon={Inbox} label="Demandes" />
              <Item to="/documents" icon={FileText} label="Documents générés" />
              <Item to="/modeles" icon={FilePen} label="Modèles" />
            </>
          )}

          <Section title="Intelligence artificielle" />
          <Item to="/chatbot" icon={Bot} label="Chatbot" />
          <Item to="/recherche" icon={Search} label="Recherche IA" />
          {roles.isStaff && <Item to="/assistant" icon={PenTool} label="Assistant admin." />}
          {roles.isStaff && <Item to="/analyse" icon={LineChart} label="Analyse IA" />}

          {roles.isAdmin && (
            <>
              <Section title="Administration" />
              <Item to="/utilisateurs" icon={UsersRound} label="Utilisateurs" />
              <Item to="/journal" icon={ClipboardList} label="Journal" />
            </>
          )}
        </nav>
      </aside>

      {open && <div className="fixed inset-0 z-30 bg-black/30 md:hidden" onClick={() => setOpen(false)} />}

      {/* Main */}
      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="relative z-50 flex items-center justify-between border-b border-[#e3ebe4] bg-white/95 px-4 py-3 shadow-sm backdrop-blur">
          <button className="btn-ghost btn-sm md:hidden" onClick={() => setOpen(true)}>
            <Menu className="h-5 w-5" />
          </button>
          <div className="flex-1" />
          <div className="flex items-center gap-3">
            {roles.isAdmin && <NotificationBell />}
            {anneeCourante && (
              <span className="chip hidden items-center gap-1 sm:inline-flex">
                <CalendarRange className="h-3.5 w-3.5" /> {anneeCourante.libelle}
              </span>
            )}
            <span className="badge hidden items-center bg-brand-50 text-brand-700 sm:inline-flex">
              <Bot className="mr-1 h-3.5 w-3.5" /> IA active
            </span>
            <div className="relative">
              <button onClick={() => setMenu((m) => !m)} className="flex items-center gap-2 rounded-xl px-1.5 py-1 hover:bg-brand-50">
                <span className="flex h-8 w-8 items-center justify-center rounded-full bg-brand-600 text-xs font-semibold text-white">{initials}</span>
                <span className="hidden text-sm font-medium text-slate-700 sm:inline">{user?.full_name}</span>
              </button>
              {menu && (
                <div className="absolute right-0 z-50 mt-1 w-52 rounded-lg border border-slate-100 bg-white py-1 shadow-soft" onMouseLeave={() => setMenu(false)}>
                  <div className="px-3 py-1.5 text-xs text-slate-400">{user?.role_display}</div>
                  <button className="flex w-full items-center gap-2 px-3 py-2 text-sm hover:bg-slate-50" onClick={() => { setMenu(false); nav("/profil"); }}>
                    <UserCircle className="h-4 w-4" /> Mon profil
                  </button>
                  <button className="flex w-full items-center gap-2 px-3 py-2 text-sm hover:bg-slate-50" onClick={() => { setMenu(false); nav("/profil?pwd=1"); }}>
                    <KeyRound className="h-4 w-4" /> Mot de passe
                  </button>
                  <button className="flex w-full items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-red-50" onClick={logout}>
                    <LogOut className="h-4 w-4" /> Déconnexion
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto bg-[#f3f6f2] p-4 md:p-7">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
