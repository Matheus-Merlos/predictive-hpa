from fields import IntegerField, StringField, NestedField, NumberField, ArrayField
from crd import CRD 

class PredictiveHPA(
    CRD,
    group="utfpr.edu.br",
    version="v1alpha1",
    scope="Namespaced",
    shortNames=["phpa"]
):
    maximum_replicas = IntegerField('maxReplicas', required=True, minimum_value=0, maximum_value=999)
    minimum_replicas = IntegerField('minReplicas', required=True, minimum_value=0, maximum_value=999)
    prometheus_url = StringField('prometheusUrl', required=True, minimum_length=3, maximum_length=999)

    reactive_nested = NestedField(
        name='reactive',
        required=False,
        fields={
            "target_cpu_utilization_percentage": NumberField('targetCPUUtilizationPercentage', required=True, minimum_value=0, maximum_value=100),
            "target_memory_utilization_percentage": NumberField('targetMemoryUtilizationPercentage', required=True, minimum_value=0, maximum_value=100)
        }
    )

    config = NestedField(
        name='config',
        required=True,
        fields={
            'warmup_time_days': IntegerField('warmupTimeDays', required=True, minimum_value=7, maximum_value=60),
            'retention_time_days': IntegerField('retentionTimeDays', required=True, minimum_value=3, maximum_value=366),
            'lookahead_minutes': IntegerField('lookAheadMinutes', required=True, minimum_value=5, maximum_value=1440),
            'retrain_schedule': StringField(
                name='retrainSchedule',
                required=True,
                minimum_length=5,
                maximum_length=15,
                # Pattern regex de cron expression de 5 números (min, hora, dia, mes, dia_semana)
                # Gerado pelo Google Gemini (e testado manualmente por mim)
                pattern=r"^(\*(/[1-9]\d*|0)?|([0-5]?\d)(-[0-5]?\d)?(,[0-5]?\d(-[0-5]?\d)?)*)(/[1-9]\d*)?\s+(\*(/[1-9]\d*|0)?|([01]?\d|2[0-3])(-([01]?\d|2[0-3]))?(,([01]?\d|2[0-3])(-([01]?\d|2[0-3]))?)*)(/[1-9]\d*)?\s+(\*(/[1-9]\d*|0)?|([1-9]|[12]\d|3[01])(-([1-9]|[12]\d|3[01]))?(,([1-9]|[12]\d|3[01])(-([1-9]|[12]\d|3[01]))?)*)(/[1-9]\d*)?\s+(\*(/[1-9]\d*|0)?|([1-9]|1[0-2])(-([1-9]|1[0-2]))?|(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(-(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC))?)(/[1-9]\d*)?\s+(\*(/[1-9]\d*|0)?|([0-7])(-([0-7]))?|(SUN|MON|TUE|WED|THU|FRI|SAT)(-(SUN|MON|TUE|WED|THU|FRI|SAT))?)(/[1-9]\d*)?$"
            )
        }
    )

    selector = NestedField(
        name='selector',
        required=True,
        fields={
            'api_version': StringField('apiVersion', required=True, minimum_length=3, maximum_length=99),
            'kind': StringField('kind', required=True, minimum_length=3, maximum_length=99),
            'name': StringField('name', required=True, minimum_length=3, maximum_length=99)
        }
    )

    storage = NestedField(
        name='storage',
        required=True,
        fields={
            'storage_class': StringField('storageClass', required=True, minimum_length=3, maximum_length=99),
            'size': StringField('size', required=True, minimum_length=3, maximum_length=10),
            'access_modes': ArrayField(
                name='accessModes',
                required=True,
                type=StringField(
                    name='accessMode',
                    required=True,
                    maximum_length=100,
                    minimum_length=3
                ),
                minimum_items=1,
                maximum_items=5,
                unique_items=True
            )
        }
    )

def main() -> None:
    with open('crd.yaml', 'w', encoding='utf-8') as file:
        file.write(PredictiveHPA.to_yaml())

if __name__ == "__main__":
    main()