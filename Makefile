CLUSTER_NAME := predictive-hpa-local
KIND_IMAGE := kindest/node:v1.36.4
FLANNEL_VERSION := v0.28.11
CNI_PLUGINS_VERSION := v1.6.2

setup-dev:
	kind create cluster \
		--config hack/local-kind/cluster.yaml \
		--name $(CLUSTER_NAME) \
		--image $(KIND_IMAGE)
	kubectl apply -f https://github.com/flannel-io/flannel/releases/download/$(FLANNEL_VERSION)/kube-flannel.yml
	docker exec $(CLUSTER_NAME)-control-plane sh -c ' \
		set -euo pipefail; \
		ARCH=$$(uname -m); \
		case "$$ARCH" in \
			x86_64) CNI_ARCH="amd64" ;; \
			aarch64) CNI_ARCH="arm64" ;; \
			*) echo "Architecture not supported: $$ARCH" >&2; exit 1 ;; \
		esac; \
		if [ ! -x /opt/cni/bin/bridge ]; then \
			URL="https://github.com/containernetworking/plugins/releases/download/$(CNI_PLUGINS_VERSION)/cni-plugins-linux-$${CNI_ARCH}-$(CNI_PLUGINS_VERSION).tgz"; \
			if command -v curl >/dev/null 2>&1; then \
				curl -fsSL "$$URL" -o /tmp/cni.tgz; \
			elif command -v wget >/dev/null 2>&1; then \
				wget -qO /tmp/cni.tgz "$$URL"; \
			else \
				echo "Nor curl nor wget found in node" >&2; \
				exit 1; \
			fi; \
			tar -xzf /tmp/cni.tgz -C /tmp ./bridge; \
			mv /tmp/bridge /opt/cni/bin/bridge; \
			chmod +x /opt/cni/bin/bridge; \
			rm -f /tmp/cni.tgz; \
		fi \
	'

destroy-dev:
	kind delete cluster --name predictive-hpa-local

generate-crd:
	uv run --directory hack/crd-gen main.py
	mv hack/crd-gen/crd.yaml chart/templates/crd.yaml

sync-crd: generate-crd
	helm upgrade --install predictive-hpa-controller \
		chart/ \
		--namespace predictive-hpa \
		--create-namespace \
		--atomic \
		--timeout 60s

