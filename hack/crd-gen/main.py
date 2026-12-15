from dataclasses import dataclass
from abc import abstractmethod, ABC
from typing import Any
import json

@dataclass
class Field(ABC):
    name: str | None = None
    required: bool = False

    @abstractmethod
    def to_schema(self) -> dict:
        ...


@dataclass
class IntegerField(Field):
    minimum_value: int | None = None
    maximum_value: int | None = None

    def to_schema(self) -> dict:
        schema: dict = {"type": "integer"}
        if self.minimum_value is not None:
            schema["minimum"] = self.minimum_value
        if self.maximum_value is not None:
            schema["maximum"] = self.maximum_value
        return schema


class MetaCRD(type):
    def __new__(mcs, name: str, bases, namespace: dict[str, Any], **kwargs):
        is_base = kwargs.pop('_is_base', False)
        cls = super().__new__(mcs, name, bases, namespace)
        if is_base:
            return cls

        parsed_kwargs = mcs.check_required_kwargs(["group", "scope", "version"], kwargs)
        if not parsed_kwargs["hasAllRequiredFields"]:
            raise SyntaxError(f"Required fields '{parsed_kwargs['missingFields']}' not provided in CRD class creation")

        fields = [attribute_value for _, attribute_value in namespace.items() if isinstance(attribute_value, Field)]

        group = kwargs.get("group")
        scope = kwargs.get("scope")
        version = kwargs.get("version")
        required_fields: list[str] = [field.name for field in fields if field.required]
        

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
                                        "required": required_fields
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
    MaximumReplicas = IntegerField('maxReplicas', required=True, minimum_value=0, maximum_value=999)
    MinimumReplicas = IntegerField('minReplicas', required=True, minimum_value=0, maximum_value=999)