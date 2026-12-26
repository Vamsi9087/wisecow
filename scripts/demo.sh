#!/usr/bin/env bash
set -euo pipefail
[[ $(kubectl config current-context) == kind-wisecow ]] || exit 1
dir=$(mktemp -d)
trap 'if [[ -n ${pid:-} ]]; then kill "$pid" || true; fi; rm -f "$dir/key" "$dir/crt"; rmdir "$dir"' EXIT
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj /CN=localhost \
  -addext subjectAltName=DNS:localhost -keyout "$dir/key" -out "$dir/crt"
kubectl create secret tls wisecow-tls --cert="$dir/crt" --key="$dir/key" --dry-run=client -o yaml | kubectl apply -f -
sed "s|wisecow:local|$1|" k8s/app.yaml | kubectl apply -f -
kubectl rollout status deployment/wisecow --timeout=180s
kubectl port-forward --address 127.0.0.1 service/wisecow 8443:443 &
pid=$!
curl --retry 5 --retry-all-errors --max-time 6 -fsS --cacert "$dir/crt" https://localhost:8443/ | grep '<pre>'
python3 scripts/health.py https://localhost:8443/ --ca "$dir/crt"
