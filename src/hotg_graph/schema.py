"""Pydantic models. EntityType follows the cookbook; dates and evidence are added."""
from typing import Literal

from pydantic import BaseModel

EntityType = Literal["PERSON", "ORGANIZATION", "LOCATION", "EVENT", "ARTIFACT"]
ENTITY_TYPES = ["PERSON", "ORGANIZATION", "LOCATION", "EVENT", "ARTIFACT"]

RelationCategory = Literal[
    "family", "rule_and_office", "conflict", "alliance_and_politics", "church",
    "participation", "place", "membership", "creation", "other"]
DateKind = Literal["birth", "death", "reign_or_office", "activity", "event", "founded", "ended"]


class DateMention(BaseModel):
    kind: DateKind
    start_year: int | None
    end_year: int | None


class Entity(BaseModel):
    name: str
    aliases: list[str]
    type: EntityType
    description: str
    dates: list[DateMention]


class Relation(BaseModel):
    source: str
    predicate: str
    category: RelationCategory
    target: str
    start_year: int | None
    end_year: int | None
    paragraph: int
    evidence: str


class ExtractedGraph(BaseModel):
    entities: list[Entity]
    relations: list[Relation]


class Cluster(BaseModel):
    canonical: str
    members: list[int]


class ResolvedClusters(BaseModel):
    clusters: list[Cluster]
