from dataclasses import dataclass
from abc import ABC, abstractmethod

 # Base class
@dataclass
class Field(ABC):
    name: str
    required: bool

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


@dataclass
class StringField(Field):
    minimum_length: int | None = None
    maximum_length: int | None = None
    pattern: str | None = None
    enum: list[str] | None = None

    def to_schema(self) -> dict:
        schema: dict = {"type": "string"}
        if self.minimum_length is not None:
            schema["minLength"] = self.minimum_length

        if self.maximum_length is not None:
            schema["maxLength"] = self.maximum_length

        if self.pattern is not None:
            schema["pattern"] = self.pattern

        if self.enum is not None:
            schema["enum"] = self.pattern        

        return schema


@dataclass
class NestedField(Field):
    fields: dict[str, Field]

    def to_schema(self):
        schema: dict = {
            "type": "object",
            "properties": {}
        }
        if len(self.fields) == 0 or self.fields is None:
            raise AttributeError("NestedField specified without fields")

        required_fields = [field.name for field in self.fields.values() if field.required]
        if required_fields:
            schema["required"] = required_fields

        for field in self.fields.values():
            schema["properties"].update({
                field.name: field.to_schema()
            })

        return schema