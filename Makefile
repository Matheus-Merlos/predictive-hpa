setup-dev:
	kind create cluster \
		--config hack/local-kind/cluster.yaml \
		--name predictive-hpa-local \
		--image kindest/node:v1.36.4
	kubectl apply -f https://github.com/flannel-io/flannel/releases/download/v0.28.11/kube-flannel.yml

destroy-dev:
	kind delete cluster --name predictive-hpa-local