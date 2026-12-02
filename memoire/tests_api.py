# Functional tests against the running local API (disposable demo database).
import json, os, sys, urllib.request, urllib.error
BASE = os.getenv("ENI_API", "http://127.0.0.1:8000/api")
PW = os.environ["ENI_DEMO_PASSWORD"]  # password of the local demo accounts
sys.stdout.reconfigure(encoding="utf-8")
ok_total = [0, 0]

def call(method, path, token=None, body=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=None if body is None else json.dumps(body).encode())
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            ct = r.headers.get("Content-Type", "")
            return r.status, (json.loads(raw) if "json" in ct else raw)
    except urllib.error.HTTPError as e:
        return e.code, None

def check(num, label, got, expected):
    ok = got == expected
    ok_total[0] += ok
    ok_total[1] += 1
    print(f"T{num:02d} {label:<52} attendu {expected!s:<6} obtenu {got!s:<6} {'OK' if ok else 'ECHEC'}")

def login(user, pw=PW):
    return call("POST", "/auth/login/", body={"username": user, "password": pw})

st, _ = call("GET", "/etudiants/")
check(1, "Liste des étudiants sans jeton", st, 401)
st, _ = login("admin.demo", "mauvais-mot-de-passe")
check(2, "Connexion avec un mauvais mot de passe", st, 401)
st, adm = login("admin.demo")
check(3, "Connexion administrateur", st, 200)
_, sco = login("scolarite.demo")
_, etu = login("etudiant.demo")
A, S_, E = adm["access"], sco["access"], etu["access"]
check(4, "Étudiant : accès à la liste des étudiants", call("GET", "/etudiants/", E)[0], 403)
check(5, "Scolarité : accès à la liste des étudiants", call("GET", "/etudiants/", S_)[0], 200)
check(6, "Scolarité : gestion des comptes utilisateurs", call("GET", "/users/", S_)[0], 403)
check(7, "Administrateur : gestion des comptes", call("GET", "/users/", A)[0], 200)

_, seances = call("GET", "/seances/", S_)
s = (seances.get("results") if isinstance(seances, dict) else seances)[0]
dup = {k: s[k] for k in ("annee", "filiere", "niveau", "matiere", "enseignant", "salle",
                          "jour", "heure_debut", "heure_fin", "type_seance")}
st, new = call("POST", "/seances/", S_, dup)
check(8, "Séance en doublon : conflit signalé", bool(new and new.get("has_conflict")), True)
if new:
    call("DELETE", f"/seances/{new['id']}/", S_)

_, dem = call("GET", "/demandes-documents/", S_)
d = (dem.get("results") if isinstance(dem, dict) else dem)[0]
st, d2 = call("POST", f"/demandes-documents/{d['id']}/set_status/", S_, {"statut": "VALIDEE"})
check(9, "Validation d'une demande de document", d2 and d2["statut"], "VALIDEE")
st, doc = call("POST", "/documents-generes/", S_, {
    "student": d["student"], "demande": d["id"], "type_document": "ATTESTATION",
    "titre": "Attestation d'inscription",
    "contenu": "Je soussigné(e), responsable de la scolarité de l'Université ENI, atteste que "
               "l'étudiant(e) est régulièrement inscrit(e) pour l'année universitaire 2024-2025."})
check(10, "Création du document", st, 201)
st, v = call("POST", f"/documents-generes/{doc['id']}/validate/", S_)
check(11, "Validation du document par un responsable", v and v["valide"], True)
st, pdf = call("GET", f"/documents-generes/{doc['id']}/pdf/", S_)
check(12, "Génération du PDF (signature %PDF)", pdf[:4] == b"%PDF", True)
st, ia = call("POST", "/ia/chat/", E, {"history": [{"role": "user", "content": "Comment obtenir une attestation ?"}]})
check(13, "Assistant IA sans clé : moteur local", ia and ia["via_openai"], False)
check(14, "Étudiant : analyse administrative par IA", call("POST", "/ia/analyse/", E, {})[0], 403)
_, j = call("GET", "/journal/", S_)
check(15, "Journal d'audit alimenté", (j.get("count", 0) if isinstance(j, dict) else len(j)) > 0, True)
print(f"\nRésultat : {ok_total[0]}/{ok_total[1]} tests réussis")
