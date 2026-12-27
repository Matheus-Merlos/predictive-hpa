import kopf
import kr8s

PredictiveHPA = kr8s.objects.new_class(kind="PredictiveHPA", version="utfpr.edu.br/v1alpha1", namespaced=True, plural="predictivehpas")

@kopf.on.create("utfpr.edu.br", "v1alpha1", "predictivehpas")
async def handle_predictive_hpa_creation(body, name, namespace, logger, **kwargs):
    logger.info("New PredictiveHPA Detected, creating objects")
    manifest = PredictiveHPA(body)

    configmap = kr8s.objects.ConfigMap({
            "apiVersion": "v1",
            "kind": "ConfigMap",
            "metadata": {
                "name": f"{name}-config",
                "namespace": namespace
            },
            "data": {
                "config.toml": f"""
[config]
prometheus_url = {manifest.spec.prometheusUrl}
min_replicas = {manifest.spec.minReplicas}
max_replicas = {manifest.spec.maxReplicas}

[reactive]
target_cpu = {manifest.spec.reactive.targetCPUUtilizationPercentage}
target_mem = {manifest.spec.reactive.targetMemoryUtilizationPercentage}

[predictive]
warmup_time_days = {manifest.spec.config.warmupTimeDays}
retention_time_days = {manifest.spec.config.retentionTimeDays}
lookahead_minutes = {manifest.spec.config.lookAheadMinutes}
retrain_schedule_cron = {manifest.spec.config.retrainSchedule}

[target]
apiVersion = {manifest.spec.selector.apiVersion}
kind = {manifest.spec.selector.kind}
name = {manifest.spec.selector.name}
"""
            }
        }, 
        namespace=namespace
    )

    persistent_volume_claim = kr8s.objects.PersistentVolumeClaim({
            "apiVersion": "v1",
            "kind": "PersistentVolumeClaim",
            "metadata": {
                "name": f"{name}-data",
                "namespace": namespace
            },
            "spec": {
                "storageClassName": manifest.spec.storage.storageClass,
                "accessModes": manifest.spec.storage.accessModes,
                "resources": {
                    "requests": {
                        "storage": manifest.spec.storage.size
                    }
                }
            }
        },
        namespace= namespace
    )

    configmap.create()
    configmap.set_owner(manifest)
    logger.info("ConfigMap successfully created")

    persistent_volume_claim.create()
    persistent_volume_claim.set_owner(manifest)
    logger.info("PVC created with success")

    inference_pod = kr8s.objects.Pod({
            "apiVersion": "v1",
            "kind": "Pod",
            "metadata": {
                "name": name,
                "namespace": namespace
            },
            "spec": {
                "volumes": [
                    {
                        "name": "data-pvc",
                        "persistentVolumeClaim": {
                            "claimName": persistent_volume_claim.name
                        }
                    },
                    {
                        "name": "config",
                        "configMap": {
                            "name": configmap.name,
                            "defaultMode": 0o644
                        }
                    }
                ],
                "containers": [
                    {
                        "name": "lstm",
                        "image": "busybox:latest",
                        "imagePullPolicy": "IfNotPresent",
                        "command": ["sleep", "infinity"],
                        "volumeMounts": [
                            {
                                "mountPath": "/etc/predictive-hpa/data",
                                "name": "data-pvc"
                            },
                            {
                                "mountPath": "/etc/predictive-hpa/config.toml",
                                "name": "config",
                                "subPath": "config.toml",
                                "readOnly": True
                            }
                        ]
                    }
                ]
            }
        },
        namespace=namespace
    )

    inference_pod.create()
    inference_pod.set_owner(manifest)
