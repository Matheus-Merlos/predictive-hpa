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
                "name": name,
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
storage_class = {manifest.spec.storage.storageClass}
storage_size = {manifest.spec.storage.size}
access_modes = {manifest.spec.storage.accessModes}

[target]
apiVersion = {manifest.spec.selector.apiVersion}
kind = {manifest.spec.selector.kind}
name = {manifest.spec.selector.name}
"""
            }
        }, 
        namespace=manifest.namespace
    )

    configmap.create()
    configmap.set_owner(manifest)

if __name__ == "__main__":
    ...
