# ENI GKE helpers for Git Bash. Load this file from ~/.bashrc.
ENI_KUBE_CONTEXT="gke_eni-universite-b9124bd9_africa-south1_eni"
ENI_NAMESPACE="eni"

_eni_kubectl() {
  kubectl --context="$ENI_KUBE_CONTEXT" "$@"
}

cluster() {
  echo "Cluster ENI : $ENI_KUBE_CONTEXT"
  _eni_kubectl config get-contexts "$ENI_KUBE_CONTEXT" || return
  _eni_kubectl cluster-info
}

zone() {
  _eni_kubectl get nodes -L topology.kubernetes.io/zone
}

espaces() {
  _eni_kubectl get namespaces -o custom-columns='ESPACE:.metadata.name,ETAT:.status.phase'
}

pods() {
  _eni_kubectl -n "$ENI_NAMESPACE" get pods \
    -l 'app in (backend,frontend)' \
    --field-selector=status.phase=Running \
    -o custom-columns='POD:.metadata.name,ETAT:.status.phase'
}

topologie() {
  echo "Noeuds et zones :"
  _eni_kubectl get nodes -L topology.kubernetes.io/zone -o wide || return
  echo
  echo "Pods du namespace $ENI_NAMESPACE :"
  pods
}

tuepod() {
  if [[ $# -gt 1 || ( $# -eq 1 && "$1" != "backend" ) ]]; then
    echo "Usage : tuepod [backend]" >&2
    return 2
  fi
  local ready
  ready=$(_eni_kubectl -n "$ENI_NAMESPACE" get deployment backend -o jsonpath='{.status.readyReplicas}') || return
  ready="${ready:-0}"
  if [[ ! "$ready" =~ ^[0-9]+$ ]] || (( ready < 2 )); then
    echo "Suppression annulee : il faut au moins 2 replicas backend prets." >&2
    return 1
  fi
  local pod
  pod=$(_eni_kubectl -n "$ENI_NAMESPACE" get pods -l app=backend \
    --field-selector=status.phase=Running -o jsonpath='{.items[0].metadata.name}') || return
  if [[ -z "$pod" ]]; then
    echo "Aucun pod backend en marche n'a ete trouve." >&2
    return 1
  fi
  echo "Cluster ENI | namespace $ENI_NAMESPACE | backend pret : $ready replicas"
  local confirmation
  read -r -p "Supprimer une replica backend et la laisser se recreer ? (o/N) : " confirmation
  if [[ "$confirmation" != "o" && "$confirmation" != "O" && "$confirmation" != "oui" && "$confirmation" != "OUI" ]]; then
    echo "Suppression annulee."
    return 1
  fi
  if _eni_kubectl -n "$ENI_NAMESPACE" delete pod "$pod" --wait=false >/dev/null; then
    echo "Suppression du pod backend demandee. Lance surveille pour voir le compteur revenir a l'etat souhaite."
  fi
}

surveille() {
  echo "Replicas backend/frontend (pretes/souhaitees). Ctrl+C pour arreter."
  _eni_kubectl -n "$ENI_NAMESPACE" get deployments \
    --watch \
    --no-headers \
    -o custom-columns='APPLICATION:.metadata.name,PRETES:.status.readyReplicas,SOUHAITEES:.spec.replicas' |
    awk '
      BEGIN { print "APPLICATION  REPLICAS" }
      NF >= 3 {
        app=$1; ready=$2; wanted=$3
        if (app != "backend" && app != "frontend") next
        if (ready == last_ready[app] && wanted == last_wanted[app]) next
        printf "%-12s %s/%s\n", app, ready, wanted
        last_ready[app]=ready; last_wanted[app]=wanted
        fflush()
      }
    '
}

k8saide() {
  cat <<'EOF'
Commandes ENI disponibles :
  cluster                  informations du cluster GKE ENI
  zone                     noeuds et zones de ce cluster
  espaces                  namespaces de ce cluster
  pods                     pods applicatifs ENI dans le namespace eni
  topologie                zones et emplacement des pods ENI
  surveille                suivre le nombre de replicas backend/frontend prets
  tuepod [backend]         supprimer une replica backend puis la laisser se recreer
EOF
}
