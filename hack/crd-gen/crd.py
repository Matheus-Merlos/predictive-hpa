from fields import Field
from typing import Any
import yaml

class _MetaCRD(type):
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
                "group": group,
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
                        "schema": {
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

        return cls


    def to_yaml(cls) -> str:
        return yaml.safe_dump(cls.manifest, sort_keys=False, allow_unicode=True)

    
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


class CRD(metaclass=_MetaCRD, _is_base=True):
    ...