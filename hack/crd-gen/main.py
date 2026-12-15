from fields import IntegerField, Field, StringField, NestedField
from typing import Any
import json


class MetaCRD(type):
    def __new__(mcs, name: str, bases, namespace: dict[str, Any], **kwargs):
        is_base = kwargs.pop('_is_base', False)
        cls = super().__new__(mcs, name, bases, namespace)
        if is_base:
            return cls

        parsed_kwargs = mcs.check_required_kwargs(["group", "scope", "version"], kwargs)
        if not parsed_kwargs["hasAllRequiredFields"]:
            raise SyntaxError(f"Required fields '{parsed_kwargs['missingFields']}' not provided in CRD class creation")

        fields = [attribute_value for attribute_value in namespace.values() if isinstance(attribute_value, Field)]

        group = kwargs.get("group")
        scope = kwargs.get("scope")
        version = kwargs.get("version")
        required_fields: list[str] = [field.name for field in fields if field.required]
        properties = {field.name: field.to_schema() for field in fields}
        

        cls.manifest = {
            "apiVersion": "apiextensions.k8s.io/v1",
            "kind": "CustomResourceDefinition",
            "metadata": {
                "name": f"{name.lower()}s.{group}"
            },
            "spec": {
                "names": {
                    "kind": name,
                    "listKind": f"{name}List",
                    "plural": f"{name.lower()}s",
                    "singular": name.lower()
                },
                "scope": scope,
                "versions": [
                    {
                        "name": version,
                        "served": True,
                        "storage": True,
                        "scheme": {
                            "openAPIV3Schema": {
                                "type": "object", 
                                "properties": {
                                    "spec": {
                                        "type": "object",
                                        "required": required_fields,
                                        "properties": properties
                                    }
                                }
                            }
                        }
                    }
                ]
            }
        }

        print(json.dumps(cls.manifest, indent=4, ensure_ascii=False, default=str))

        return cls

    
    def check_required_kwargs(required_kwargs: list[str], kwargs: dict[str, Any]) -> dict[str, str]:
        kwargs_keys = kwargs.keys()
        missing_kwargs = list()
        for required_kwarg in required_kwargs:
            if required_kwarg not in kwargs_keys:
                missing_kwargs.append(required_kwarg)

        if len(missing_kwargs) > 0:
            return {
                "hasAllRequiredFields": False,
                "missingFields": missing_kwargs
            }
        return {
            "hasAllRequiredFields": True,
            "missingFields": []
        }


class CRD(metaclass=MetaCRD, _is_base=True):
    ...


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
    reactive_nested = NestedField('reactive', required=True, fields={
        "target_cpu_utilization_percentage": IntegerField('targetCPUUtilizationPercentage', required=True, minimum_value=0, maximum_value=100),
        "target_memory_utilization_percentage": IntegerField('targetMemoryUtilizationPercentage', required=True, minimum_value=0, maximum_value=100)
    })