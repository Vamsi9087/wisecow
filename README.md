# Cow wisdom web server

## AccuKnox assessment

[Open the live Wisecow demo](https://wisecow.3-25-238-96.sslip.io/)

Owner pushes to the default branch deploy the tested image to a
dedicated K3s runner. Caddy serves HTTPS on port 443 and keeps its
certificate on a persistent volume. A GitHub-hosted job checks the
public page. This single-node demo briefly pauses during updates.
The hostname depends on the EC2 public IPv4 address.

### Temporary Kind test

HTTPS client → Service 443 → Caddy 8443 → Wisecow 4499.
Two pods serve requests. TLS ends inside each pod.
The Service is cluster-only. Use port forwarding for local access.

### Test on a fresh local cluster

Install Docker, Kind, kubectl, OpenSSL, curl and Python 3.
Run these commands from the repository root.

    docker build -t wisecow:local .
    kind create cluster --name wisecow
    kind load docker-image wisecow:local --name wisecow
    bash scripts/demo.sh wisecow:local

The demo creates a one-day localhost certificate and verifies HTTPS.
It stops port forwarding after the check. To reopen it, run

    kubectl port-forward --address 127.0.0.1 service/wisecow 8443:443

In another terminal, run

    kubectl get secret wisecow-tls -o jsonpath='{.data.tls\\.crt}' | base64 -d > "$HOME/wisecow-demo.crt"
    python3 scripts/health.py https://localhost:8443/ --ca "$HOME/wisecow-demo.crt"

Remove the demo cluster with `kind delete cluster --name wisecow`.

### GitHub Actions

Each push publishes a commit-tagged image to GHCR and tests it
in a fresh Kind cluster. The runner removes the cluster on exit.
Enable Actions and allow package writes in your own repository.

For persistent deployment, use a reachable cluster with a dedicated
namespace and scoped kubeconfig. Pre-create the wisecow-tls Secret
with a certificate matching your hostname. Grant the cluster pull
access to the image, using a default ServiceAccount imagePullSecret
for private packages. Store the base64 kubeconfig in the Actions
secret KUBE_CONFIG_B64. Protect the default branch and set the repository
variable DEPLOY_ENABLED to true. Passing default branch builds then deploy.
Restart the deployment after changing the certificate.

### Python tasks 3 and 4

    python3 scripts/logs.py /var/log/nginx/access.log
    python3 scripts/health.py https://example.org

The log report counts 404s and lists the top ten pages and IPs.
The checker follows redirects. Final 2xx returns 0. Errors return 1.

## Original upstream instructions

## Prerequisites

```
sudo apt install fortune-mod cowsay -y
```

## How to use?

1. Run `./wisecow.sh`
2. Point the browser to server port (default 4499)

## What to expect?
![wisecow](https://github.com/nyrahul/wisecow/assets/9133227/8d6bfde3-4a5a-480e-8d55-3fef60300d98)

# Problem Statement
Deploy the wisecow application as a k8s app

## Requirement
1. Create Dockerfile for the image and corresponding k8s manifest to deploy in k8s env. The wisecow service should be exposed as k8s service.
2. Github action for creating new image when changes are made to this repo
3. [Challenge goal]: Enable secure TLS communication for the wisecow app.

## Expected Artifacts
1. Github repo containing the app with corresponding dockerfile, k8s manifest, any other artifacts needed.
2. Github repo with corresponding github action.
3. Github repo should be kept private and the access should be enabled for following github IDs: nyrahul
