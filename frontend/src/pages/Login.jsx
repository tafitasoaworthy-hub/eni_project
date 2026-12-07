import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { Spinner } from "../components/ui";
import { GraduationCap, LogIn, ShieldCheck } from "lucide-react";

export default function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [username, setU] = useState("");
  const [password, setP] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(username, password);
      nav("/");
    } catch (err) {
      setError(
        err.response?.status === 401
          ? "Nom d'utilisateur ou mot de passe incorrect."
          : "Connexion impossible. Vérifiez que le serveur est démarré."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-[#f3f5f8] lg:grid lg:grid-cols-[1.05fr_.95fr]">
      <section className="relative hidden overflow-hidden bg-ink px-12 py-10 text-white lg:flex lg:flex-col lg:justify-between xl:px-20">
        <div className="pointer-events-none absolute -right-32 -top-28 h-[30rem] w-[30rem] rounded-full border-[70px] border-brand-500/15" />
        <div className="pointer-events-none absolute bottom-10 right-12 h-56 w-56 rounded-full bg-brand-500/20 blur-3xl" />
        <div className="relative flex items-center gap-3">
          <img src="/logo.jpg" alt="Logo de l’Université ENI" className="h-12 w-12 rounded-2xl bg-white object-cover p-1" />
          <div>
            <p className="font-bold tracking-wide">Université ENI</p>
            <p className="text-xs text-brand-100/75">Fianarantsoa · Madagascar</p>
          </div>
        </div>
        <div className="relative max-w-xl py-14">
          <span className="mb-5 inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3 py-1.5 text-xs font-medium text-brand-100">
            <GraduationCap className="h-4 w-4" /> PORTAIL UNIVERSITAIRE
          </span>
          <h1 className="text-4xl font-bold leading-tight xl:text-5xl">Toute la vie universitaire, au même endroit.</h1>
          <p className="mt-5 max-w-lg text-base leading-7 text-white/70">Accédez simplement à votre scolarité, vos emplois du temps et aux services de l’ENI.</p>
          <div className="mt-8 flex items-center gap-2 text-sm text-brand-100/90">
            <ShieldCheck className="h-5 w-5" /> Un espace sécurisé pour la communauté universitaire
          </div>
        </div>
        <p className="relative text-xs text-white/45">Plateforme de Gestion Universitaire</p>
      </section>

      <section className="flex min-h-screen items-center justify-center p-5 sm:p-8">
        <div className="w-full max-w-md rounded-3xl border border-[#e5e9ef] bg-white p-7 shadow-[0_24px_70px_rgba(25,39,58,.12)] sm:p-10">
          <div className="mb-8 text-center lg:text-left">
            <img src="/logo.jpg" alt="Logo de l’Université ENI" className="mx-auto mb-4 h-14 w-14 rounded-2xl object-cover lg:hidden" />
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-brand-600">Espace de connexion</p>
            <h2 className="mt-2 text-2xl font-bold tracking-tight text-ink">Ravi de vous revoir</h2>
            <p className="mt-2 text-sm leading-6 text-slate-500">Connectez-vous pour accéder à votre espace universitaire.</p>
          </div>
          {error && <div className="mb-5 rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>}
          <form onSubmit={submit} className="space-y-5">
            <div>
              <label className="label">Adresse e-mail ou nom d'utilisateur</label>
              <input className="input" value={username} onChange={(e) => setU(e.target.value)} autoFocus required />
            </div>
            <div>
              <label className="label">Mot de passe</label>
              <input type="password" className="input" value={password} onChange={(e) => setP(e.target.value)} required />
            </div>
            <button className="btn-primary mt-2 w-full !py-3" disabled={loading}>
              {loading ? <Spinner className="h-4 w-4" /> : <LogIn className="h-4 w-4" />} Se connecter
            </button>
          </form>
          <p className="mt-7 text-center text-xs text-slate-400">Université ENI · Portail de gestion universitaire</p>
        </div>
      </section>
    </div>
  );
}
