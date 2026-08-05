#!/usr/bin/env python3
"""Validate, query, and project a threat-model evidence graph.

The JSON Schema checks artifact shape. This script checks graph semantics that
JSON Schema cannot express: referential integrity, temporal consistency,
evidence honesty (an assistant inference can never be its own confirmation),
threat-model coverage, and end-to-end evidence-to-verification traceability.
It also projects the DFD, so the diagram is generated from the graph rather
than authored beside it. It intentionally uses only the Python standard library.

Exit codes (analyze):
  0  clean, or advisory warnings only
  1  ERROR  — the artifact is internally broken or claims unearned evidence
  3  GAP    — no errors, but open work the report must carry into §4
  2  usage / unreadable input
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable


CURRENT_STATUSES = {
    "active",
    "proposed",
    "validated",
    "open",
    "accepted",
    "transferred",
    "implemented",
    "verified",
}
EPISODE_TYPES = {
    "user_statement",
    "document",
    "code_observation",
    "tool_result",
    "external_source",
    "model_inference",
    "decision",
    "review",
}
# An episode type that records the assistant reasoning about the system rather
# than observing it. Nothing may be promoted to established fact on these alone.
INFERENCE_EPISODE_TYPES = {"model_inference"}
# Statuses that assert a fact is established rather than proposed.
ESTABLISHED_STATUSES = {"validated", "verified", "implemented"}
NODE_TYPES = {
    "system",
    "actor",
    "persona",
    "asset",
    "component",
    "data_store",
    "data_flow",
    "trust_boundary",
    "environment",
    "data_class",
    "assumption",
    "observation",
    "question",
    "threat",
    "hazard",
    "control",
    "requirement",
    "test",
    "decision",
    "tracker_item",
    "external_reference",
}
NODE_STATUSES = {
    "active",
    "proposed",
    "validated",
    "refuted",
    "superseded",
    "open",
    "closed",
    "accepted",
    "transferred",
    "implemented",
    "verified",
    "retired",
}
EDGE_STATUSES = {"active", "refuted", "superseded", "retired"}
CONFIDENCE_VALUES = {"low", "medium", "high", "confirmed"}
RELATIONS = {
    "CONTAINS",
    "OWNS",
    "ORIGINATES_AT",
    "TERMINATES_AT",
    "CROSSES",
    "CARRIES",
    "LOCATED_IN",
    "PROCESSES",
    "STORES",
    "DEPENDS_ON",
    "TRUSTS",
    "DESCRIBES",
    "SUPPORTS",
    "CONTRADICTS",
    "AFFECTS",
    "DERIVED_FROM",
    "TARGETS",
    "EXPLOITS",
    "TRIGGERS",
    "MITIGATED_BY",
    "ELIMINATED_BY",
    "TRANSFERRED_TO",
    "ACCEPTED_BY",
    "SATISFIES",
    "VERIFIED_BY",
    "TRACKED_BY",
    "SUPERSEDES",
    "RELATED_TO",
}
REVIEWED_ELEMENT_TYPES = {"actor", "component", "data_store", "data_flow"}
DFD_ELEMENT_TYPES = {"actor", "component", "data_store"}
RESPONSE_RELATIONS = {
    "MITIGATED_BY",
    "ELIMINATED_BY",
    "TRANSFERRED_TO",
    "ACCEPTED_BY",
}
DEPENDENCY_RELATIONS = {"DEPENDS_ON", "DERIVED_FROM"}
TRACE_RELATIONS = {
    "SUPPORTS",
    "CONTRADICTS",
    "DERIVED_FROM",
    "TARGETS",
    "AFFECTS",
    "DEPENDS_ON",
    "MITIGATED_BY",
    "ELIMINATED_BY",
    "TRANSFERRED_TO",
    "ACCEPTED_BY",
    "SATISFIES",
    "VERIFIED_BY",
    "TRACKED_BY",
    "SUPERSEDES",
}
ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9._:-]*$")
EPISODE_ID_RE = re.compile(r"^EP[0-9]+$")
EDGE_ID_RE = re.compile(r"^E[0-9]+$")
VERSIONED_ID_RE = re.compile(r"^(?P<base>[A-Za-z][A-Za-z0-9._:-]*)\.v(?P<revision>[0-9]+)$")

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2
EXIT_GAP = 3


@dataclass(frozen=True)
class Issue:
    level: str
    code: str
    message: str


class ModelGraph:
    def __init__(self, data: dict[str, Any]) -> None:
        self.data = data
        self.episodes = self._items("episodes")
        self.nodes = self._items("nodes")
        self.edges = self._items("edges")
        self.episode_by_id = self._index(self.episodes)
        self.node_by_id = self._index(self.nodes)
        self.edge_by_id = self._index(self.edges)
        self.outgoing: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.incoming: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for edge in self.edges:
            source = edge.get("source")
            target = edge.get("target")
            if isinstance(source, str):
                self.outgoing[source].append(edge)
            if isinstance(target, str):
                self.incoming[target].append(edge)

    def _items(self, name: str) -> list[dict[str, Any]]:
        value = self.data.get(name, [])
        if not isinstance(value, list):
            return []
        return [item for item in value if isinstance(item, dict)]

    @staticmethod
    def _index(items: Iterable[dict[str, Any]]) -> dict[str, dict[str, Any]]:
        result: dict[str, dict[str, Any]] = {}
        for item in items:
            item_id = item.get("id")
            if isinstance(item_id, str) and item_id not in result:
                result[item_id] = item
        return result

    @staticmethod
    def current(item: dict[str, Any]) -> bool:
        return item.get("status", "active") in CURRENT_STATUSES and not item.get(
            "valid_to"
        )

    def cited_episodes(self, item: dict[str, Any]) -> list[dict[str, Any]]:
        provenance = item.get("provenance")
        if not isinstance(provenance, list):
            return []
        return [
            self.episode_by_id[episode_id]
            for episode_id in provenance
            if isinstance(episode_id, str) and episode_id in self.episode_by_id
        ]

    def only_inferred(self, item: dict[str, Any]) -> bool:
        """True when every cited episode is assistant reasoning, not a source."""
        episodes = self.cited_episodes(item)
        if not episodes:
            return False
        return all(
            episode.get("type") in INFERENCE_EPISODE_TYPES for episode in episodes
        )

    def effective_valid_from(self, item: dict[str, Any]) -> str | None:
        """Explicit valid_from, else the earliest cited episode's recorded_at.

        Nodes and edges inherit their start time from the evidence that
        introduced them, so a graph does not need a hand-written timestamp on
        every row (each one invented by hand is a fabrication surface).
        """
        declared = item.get("valid_from")
        if isinstance(declared, str):
            return declared
        stamps = [
            episode.get("recorded_at")
            for episode in self.cited_episodes(item)
            if isinstance(episode.get("recorded_at"), str)
            and parse_timestamp(episode.get("recorded_at")) is not None
        ]
        return min(stamps) if stamps else None

    def current_outgoing(
        self, node_id: str, relations: set[str] | None = None
    ) -> list[dict[str, Any]]:
        return [
            edge
            for edge in self.outgoing.get(node_id, [])
            if self.current(edge)
            and (relations is None or edge.get("relation") in relations)
        ]

    def current_incoming(
        self, node_id: str, relations: set[str] | None = None
    ) -> list[dict[str, Any]]:
        return [
            edge
            for edge in self.incoming.get(node_id, [])
            if self.current(edge)
            and (relations is None or edge.get("relation") in relations)
        ]

    def dependents(self, node_id: str) -> set[str]:
        """Current nodes that transitively depend on this one."""
        affected: set[str] = set()
        queue: deque[str] = deque([node_id])
        while queue:
            current_id = queue.popleft()
            for edge in self.current_incoming(current_id, DEPENDENCY_RELATIONS):
                dependent_id = str(edge.get("source"))
                if dependent_id not in affected:
                    affected.add(dependent_id)
                    queue.append(dependent_id)
        return affected


def load_graph(path: Path) -> ModelGraph:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON at line {exc.lineno}, column {exc.colno}") from exc
    if not isinstance(data, dict):
        raise ValueError("top-level JSON value must be an object")
    return ModelGraph(data)


def parse_timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def duplicate_ids(items: list[dict[str, Any]]) -> list[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for item in items:
        item_id = item.get("id")
        if isinstance(item_id, str):
            if item_id in seen:
                duplicates.add(item_id)
            seen.add(item_id)
    return sorted(duplicates)


def validate(graph: ModelGraph) -> list[Issue]:
    issues: list[Issue] = []
    for key in ("graph_version", "model", "episodes", "nodes", "edges"):
        if key not in graph.data:
            issues.append(Issue("ERROR", "missing-field", f"missing top-level {key!r}"))

    for name in ("episodes", "nodes", "edges"):
        if not isinstance(graph.data.get(name), list):
            issues.append(Issue("ERROR", "wrong-type", f"{name!r} must be an array"))

    for collection_name, items in (
        ("episode", graph.episodes),
        ("node", graph.nodes),
        ("edge", graph.edges),
    ):
        for duplicate in duplicate_ids(items):
            issues.append(
                Issue(
                    "ERROR",
                    "duplicate-id",
                    f"duplicate {collection_name} ID {duplicate}",
                )
            )

    ids_by_collection = {
        "episode": set(graph.episode_by_id),
        "node": set(graph.node_by_id),
        "edge": set(graph.edge_by_id),
    }
    collection_names = list(ids_by_collection)
    for index, left_name in enumerate(collection_names):
        for right_name in collection_names[index + 1 :]:
            for collision in sorted(
                ids_by_collection[left_name] & ids_by_collection[right_name]
            ):
                issues.append(
                    Issue(
                        "ERROR",
                        "cross-collection-id",
                        f"ID {collision} is used by both a {left_name} and a {right_name}",
                    )
                )

    for episode in graph.episodes:
        episode_id = episode.get("id")
        if not isinstance(episode_id, str) or not EPISODE_ID_RE.fullmatch(episode_id):
            issues.append(
                Issue("ERROR", "episode-id", f"invalid episode ID {episode_id!r}")
            )
        if parse_timestamp(episode.get("recorded_at")) is None:
            issues.append(
                Issue(
                    "ERROR",
                    "timestamp",
                    f"episode {episode_id!r} has an invalid recorded_at timestamp",
                )
            )
        if episode.get("type") not in EPISODE_TYPES:
            issues.append(
                Issue(
                    "ERROR",
                    "episode-type",
                    f"episode {episode_id!r} has invalid type {episode.get('type')!r}",
                )
            )
        if not isinstance(episode.get("summary"), str) or not episode.get("summary"):
            issues.append(
                Issue("ERROR", "episode-summary", f"episode {episode_id!r} needs a summary")
            )

    for node in graph.nodes:
        node_id = node.get("id")
        if not isinstance(node_id, str) or not ID_RE.fullmatch(node_id):
            issues.append(Issue("ERROR", "node-id", f"invalid node ID {node_id!r}"))
        if node.get("type") not in NODE_TYPES:
            issues.append(
                Issue(
                    "ERROR",
                    "node-type",
                    f"node {node_id!r} has invalid type {node.get('type')!r}",
                )
            )
        if node.get("status") not in NODE_STATUSES:
            issues.append(
                Issue(
                    "ERROR",
                    "node-status",
                    f"node {node_id!r} has invalid status {node.get('status')!r}",
                )
            )
        if "confidence" in node and node.get("confidence") not in CONFIDENCE_VALUES:
            issues.append(
                Issue(
                    "ERROR",
                    "confidence",
                    f"node {node_id!r} has invalid confidence {node.get('confidence')!r}",
                )
            )
        issues.extend(validate_temporal_item(graph, node, f"node {node_id!r}"))
        issues.extend(validate_provenance(graph, node, f"node {node_id!r}"))
        issues.extend(validate_evidence_honesty(graph, node, f"node {node_id!r}"))
        issues.extend(validate_version_suffix(graph, node))
        if not isinstance(node.get("label"), str) or not node.get("label"):
            issues.append(Issue("ERROR", "node-label", f"node {node_id!r} needs a label"))
        if node.get("type") == "assumption":
            for field in ("statement", "falsifier", "confidence"):
                if not node.get(field):
                    issues.append(
                        Issue(
                            "ERROR",
                            "assumption-field",
                            f"assumption {node_id!r} needs {field}",
                        )
                    )
        if node.get("type") in {"observation", "question", "decision"} and not node.get(
            "statement"
        ):
            issues.append(
                Issue(
                    "ERROR",
                    "statement-field",
                    f"{node.get('type')} {node_id!r} needs a statement",
                )
            )

    active_edge_keys: set[tuple[str, str, str]] = set()
    for edge in graph.edges:
        edge_id = edge.get("id")
        if not isinstance(edge_id, str) or not EDGE_ID_RE.fullmatch(edge_id):
            issues.append(Issue("ERROR", "edge-id", f"invalid edge ID {edge_id!r}"))
        if edge.get("relation") not in RELATIONS:
            issues.append(
                Issue(
                    "ERROR",
                    "edge-relation",
                    f"edge {edge_id!r} has invalid relation {edge.get('relation')!r}",
                )
            )
        if edge.get("status") not in EDGE_STATUSES:
            issues.append(
                Issue(
                    "ERROR",
                    "edge-status",
                    f"edge {edge_id!r} has invalid status {edge.get('status')!r}",
                )
            )
        if "confidence" in edge and edge.get("confidence") not in CONFIDENCE_VALUES:
            issues.append(
                Issue(
                    "ERROR",
                    "confidence",
                    f"edge {edge_id!r} has invalid confidence {edge.get('confidence')!r}",
                )
            )
        issues.extend(validate_temporal_item(graph, edge, f"edge {edge_id!r}"))
        issues.extend(validate_provenance(graph, edge, f"edge {edge_id!r}"))
        source = edge.get("source")
        target = edge.get("target")
        if source not in graph.node_by_id:
            issues.append(
                Issue("ERROR", "missing-endpoint", f"edge {edge_id!r} source {source!r} is missing")
            )
        if target not in graph.node_by_id:
            issues.append(
                Issue("ERROR", "missing-endpoint", f"edge {edge_id!r} target {target!r} is missing")
            )
        if source == target and edge.get("relation") != "RELATED_TO":
            issues.append(
                Issue("WARNING", "self-edge", f"edge {edge_id!r} is a self-reference")
            )
        if graph.current(edge) and isinstance(source, str) and isinstance(target, str):
            key = (source, str(edge.get("relation")), target)
            if key in active_edge_keys:
                issues.append(
                    Issue(
                        "WARNING",
                        "duplicate-edge",
                        f"duplicate active edge {source} -{edge.get('relation')}-> {target}",
                    )
                )
            active_edge_keys.add(key)

    issues.extend(validate_relation_shapes(graph))
    return issues


def validate_temporal_item(
    graph: ModelGraph, item: dict[str, Any], name: str
) -> list[Issue]:
    issues: list[Issue] = []
    start = parse_timestamp(graph.effective_valid_from(item))
    end_value = item.get("valid_to")
    end = parse_timestamp(end_value) if end_value is not None else None
    if start is None:
        issues.append(
            Issue(
                "ERROR",
                "timestamp",
                f"{name} has no usable valid_from and no dated episode to inherit one from",
            )
        )
    if end_value is not None and end is None:
        issues.append(Issue("ERROR", "timestamp", f"{name} has an invalid valid_to timestamp"))
    if start is not None and end is not None and end < start:
        issues.append(Issue("ERROR", "time-order", f"{name} ends before it starts"))
    if end_value is not None and item.get("status") in CURRENT_STATUSES:
        issues.append(
            Issue(
                "WARNING",
                "closed-current",
                f"{name} has valid_to but still uses current status {item.get('status')!r}",
            )
        )
    return issues


def validate_provenance(
    graph: ModelGraph, item: dict[str, Any], name: str
) -> list[Issue]:
    provenance = item.get("provenance")
    if not isinstance(provenance, list) or not provenance:
        return [Issue("ERROR", "provenance", f"{name} needs at least one episode")]
    issues: list[Issue] = []
    for episode_id in provenance:
        if episode_id not in graph.episode_by_id:
            issues.append(
                Issue(
                    "ERROR",
                    "missing-provenance",
                    f"{name} cites missing episode {episode_id!r}",
                )
            )
    return issues


def validate_evidence_honesty(
    graph: ModelGraph, node: dict[str, Any], name: str
) -> list[Issue]:
    """Refuse the cheapest way to make a gap disappear: claiming evidence.

    Every gap this tool reports can be silenced by editing a status string.
    These checks make the two silencing moves that matter structurally
    impossible: calling an inference an observation, and marking something
    established when nothing but the assistant's own reasoning backs it.
    """
    issues: list[Issue] = []
    if not graph.only_inferred(node):
        return issues
    node_type = node.get("type")
    status = node.get("status")
    if node_type == "observation":
        issues.append(
            Issue(
                "ERROR",
                "inference-as-observation",
                f"{name} is an observation but cites only model_inference episodes; "
                "record it as an assumption with a falsifier",
            )
        )
    elif status in ESTABLISHED_STATUSES:
        issues.append(
            Issue(
                "ERROR",
                "inference-as-evidence",
                f"{name} claims status {status!r} on model_inference episodes alone; "
                "an assistant inference cannot confirm itself",
            )
        )
    elif node.get("confidence") == "confirmed":
        issues.append(
            Issue(
                "WARNING",
                "inferred-confidence",
                f"{name} claims 'confirmed' confidence from model_inference episodes alone",
            )
        )
    return issues


def validate_version_suffix(graph: ModelGraph, node: dict[str, Any]) -> list[Issue]:
    """`ASM3.v2` must declare which stable report ID it re-versions."""
    node_id = node.get("id")
    if not isinstance(node_id, str):
        return []
    match = VERSIONED_ID_RE.fullmatch(node_id)
    if not match:
        return []
    issues: list[Issue] = []
    base = match.group("base")
    properties = node.get("properties")
    properties = properties if isinstance(properties, dict) else {}
    if properties.get("artifact_id") != base:
        issues.append(
            Issue(
                "ERROR",
                "version-artifact-id",
                f"node {node_id!r} needs properties.artifact_id == {base!r} so the report's "
                "stable ID resolves to this revision",
            )
        )
    if not graph.current_outgoing(node_id, {"SUPERSEDES"}):
        issues.append(
            Issue(
                "WARNING",
                "version-without-supersedes",
                f"node {node_id!r} is a revision but supersedes nothing",
            )
        )
    return issues


def validate_relation_shapes(graph: ModelGraph) -> list[Issue]:
    issues: list[Issue] = []
    container_types = {"system", "trust_boundary", "environment", "component"}
    expected: dict[str, tuple[set[str], set[str]]] = {
        "CONTAINS": (
            container_types,
            container_types | {"actor", "data_store", "data_flow", "asset"},
        ),
        "ORIGINATES_AT": ({"data_flow"}, {"actor", "component", "data_store"}),
        "TERMINATES_AT": ({"data_flow"}, {"actor", "component", "data_store"}),
        "CROSSES": ({"data_flow"}, {"trust_boundary"}),
        "CARRIES": ({"data_flow"}, {"asset", "data_class"}),
        "LOCATED_IN": (
            {"actor", "asset", "component", "data_store", "data_class"},
            {"environment", "trust_boundary"},
        ),
        "SUPPORTS": (
            {"observation", "test", "external_reference"},
            {"assumption", "observation"},
        ),
        "CONTRADICTS": (
            {"observation", "assumption", "external_reference"},
            {"observation", "assumption", "external_reference"},
        ),
        "DERIVED_FROM": (
            {"threat", "hazard"},
            {"observation", "assumption", "external_reference", "threat", "hazard"},
        ),
        "TARGETS": ({"threat"}, REVIEWED_ELEMENT_TYPES | {"asset", "trust_boundary", "system"}),
        "AFFECTS": (
            {"threat", "hazard"},
            REVIEWED_ELEMENT_TYPES | {"asset", "trust_boundary", "system"},
        ),
        "EXPLOITS": ({"threat"}, {"external_reference", "observation", "assumption"}),
        "TRIGGERS": ({"threat", "hazard"}, {"hazard"}),
        "MITIGATED_BY": ({"threat"}, {"control", "requirement"}),
        "ELIMINATED_BY": ({"threat"}, {"control", "decision"}),
        "TRANSFERRED_TO": ({"threat"}, {"actor", "decision"}),
        "ACCEPTED_BY": ({"threat"}, {"decision"}),
        "SATISFIES": ({"control"}, {"requirement"}),
        "VERIFIED_BY": ({"control", "requirement", "decision"}, {"test"}),
        "TRACKED_BY": ({"threat", "control", "requirement"}, {"tracker_item"}),
        "SUPERSEDES": (NODE_TYPES, NODE_TYPES),
    }
    for edge in graph.edges:
        relation = edge.get("relation")
        if relation not in expected:
            continue
        source_node = graph.node_by_id.get(edge.get("source"), {})
        target_node = graph.node_by_id.get(edge.get("target"), {})
        source_types, target_types = expected[relation]
        if source_node and source_node.get("type") not in source_types:
            issues.append(
                Issue(
                    "ERROR",
                    "relation-source-type",
                    f"edge {edge.get('id')}: {relation} cannot start at {source_node.get('type')}",
                )
            )
        if target_node and target_node.get("type") not in target_types:
            issues.append(
                Issue(
                    "ERROR",
                    "relation-target-type",
                    f"edge {edge.get('id')}: {relation} cannot end at {target_node.get('type')}",
                )
            )
        if relation == "SUPERSEDES" and source_node and target_node:
            if source_node.get("type") != target_node.get("type"):
                issues.append(
                    Issue(
                        "WARNING",
                        "supersedes-type",
                        f"edge {edge.get('id')} supersedes a different node type",
                    )
                )
    return issues


def analyze(graph: ModelGraph, stage: str = "q4") -> list[Issue]:
    issues: list[Issue] = []
    current_nodes = [node for node in graph.nodes if graph.current(node)]
    stage_number = int(stage[1])

    for node in current_nodes:
        node_id = str(node.get("id"))
        node_type = node.get("type")
        properties = node.get("properties")
        properties = properties if isinstance(properties, dict) else {}
        if node_type in DFD_ELEMENT_TYPES:
            located = graph.current_outgoing(node_id, {"LOCATED_IN"})
            if not properties.get("trust_zone") and not located:
                issues.append(
                    Issue(
                        "GAP",
                        "unzoned-element",
                        f"{node_id} ({node_type}) has no trust_zone property or LOCATED_IN edge",
                    )
                )
        if stage_number >= 2 and node_type in REVIEWED_ELEMENT_TYPES:
            targeted = any(
                graph.node_by_id.get(edge.get("source"), {}).get("type") == "threat"
                for edge in graph.current_incoming(node_id, {"TARGETS", "AFFECTS"})
            )
            disposition = properties.get("threat_review")
            rationale = properties.get("review_rationale")
            explicitly_clear = disposition == "no_applicable_threat" and bool(rationale)
            if not targeted and not explicitly_clear:
                issues.append(
                    Issue(
                        "GAP",
                        "unreviewed-element",
                        f"{node_id} ({node_type}) has no targeting threat or explicit no-threat rationale",
                    )
                )

        if node_type == "data_flow":
            if not properties.get("protocol"):
                issues.append(
                    Issue(
                        "GAP",
                        "flow-protocol",
                        f"{node_id} has no concrete protocol / operation in properties.protocol",
                    )
                )
            origins = graph.current_outgoing(node_id, {"ORIGINATES_AT"})
            destinations = graph.current_outgoing(node_id, {"TERMINATES_AT"})
            if len(origins) != 1:
                issues.append(
                    Issue("GAP", "flow-origin", f"{node_id} needs exactly one ORIGINATES_AT edge")
                )
            if len(destinations) != 1:
                issues.append(
                    Issue(
                        "GAP",
                        "flow-destination",
                        f"{node_id} needs exactly one TERMINATES_AT edge",
                    )
                )

        if node_type == "trust_boundary" and not graph.current_incoming(node_id, {"CROSSES"}):
            issues.append(
                Issue(
                    "WARNING",
                    "unused-boundary",
                    f"{node_id} is not crossed by any current data flow",
                )
            )

        if node_type == "assumption":
            if stage_number >= 4 and node.get("status") == "proposed":
                issues.append(open_assumption_issue(graph, node))
            if node.get("status") == "validated" and not graph.current_incoming(
                node_id, {"SUPPORTS"}
            ):
                issues.append(
                    Issue(
                        "GAP",
                        "unsupported-assumption",
                        f"validated assumption {node_id} has no active SUPPORTS edge",
                    )
                )

        if stage_number >= 2 and node_type == "threat":
            issues.extend(analyze_threat(graph, node, stage_number))

        if (
            stage_number >= 3
            and node_type == "requirement"
            and not graph.current_outgoing(node_id, {"VERIFIED_BY"})
        ):
            issues.append(
                Issue(
                    "GAP",
                    "unverified-requirement",
                    f"requirement {node_id} has no VERIFIED_BY test",
                )
            )
        if node_type in {"requirement", "control"} and node.get("status") == "verified":
            # A design-time model may plan verification; it may not claim it.
            tests = [
                graph.node_by_id.get(str(edge.get("target")), {})
                for edge in graph.current_outgoing(node_id, {"VERIFIED_BY"})
            ]
            if not tests or not any(test.get("status") == "verified" for test in tests):
                issues.append(
                    Issue(
                        "ERROR",
                        "unearned-verified-status",
                        f"{node_type} {node_id} is marked 'verified' but no VERIFIED_BY test has "
                        "passed; use 'implemented' or 'proposed' until one has",
                    )
                )
        if stage_number >= 4 and node_type == "test" and node.get("status") != "verified":
            issues.append(
                Issue(
                    "WARNING",
                    "planned-test",
                    f"test {node_id} is {node.get('status')!r}, not verified — "
                    "expected at design time; list it as planned verification in §4",
                )
            )

    for edge in graph.edges:
        if not graph.current(edge):
            continue
        relation = edge.get("relation")
        source = str(edge.get("source"))
        target = str(edge.get("target"))
        if relation == "CONTRADICTS":
            source_node = graph.node_by_id.get(source, {})
            target_node = graph.node_by_id.get(target, {})
            if graph.current(source_node) and graph.current(target_node):
                issues.append(
                    Issue(
                        "GAP",
                        "active-contradiction",
                        f"unresolved contradiction: {source} contradicts {target}",
                    )
                )
        if relation == "DERIVED_FROM":
            target_node = graph.node_by_id.get(target, {})
            if target_node.get("status") == "refuted":
                issues.append(
                    Issue(
                        "GAP",
                        "refuted-basis",
                        f"current node {source} is derived from refuted node {target}",
                    )
                )
        if relation == "SUPERSEDES":
            old_node = graph.node_by_id.get(target, {})
            if graph.current(old_node):
                issues.append(
                    Issue(
                        "GAP",
                        "active-superseded-node",
                        f"{source} supersedes {target}, but {target} is still current",
                    )
                )
    return issues


def open_assumption_issue(graph: ModelGraph, node: dict[str, Any]) -> Issue:
    """Rank an unresolved assumption by what breaks if the guess is wrong.

    An open assumption is normal at design time — the model is not required to
    close it, it is required to *carry* it. Leverage (how many current threats
    rest on it) is what decides its place in §4's ranked closing block, so the
    check reports that rather than demanding a status change.
    """
    node_id = str(node.get("id"))
    dependents = graph.dependents(node_id)
    threats = sorted(
        dependent
        for dependent in dependents
        if graph.node_by_id.get(dependent, {}).get("type") == "threat"
    )
    if threats:
        verb = "threat rests" if len(threats) == 1 else "threats rest"
        detail = f"{len(threats)} current {verb} on it ({', '.join(threats)})"
    else:
        detail = "no current threat depends on it — consider whether it belongs in the model"
    return Issue(
        "GAP",
        "open-assumption",
        f"{node_id} is still 'proposed': {detail}; carry it into §4 "
        '"What this draft can\'t settle (and who can)" or run its falsifier',
    )


def analyze_threat(
    graph: ModelGraph, threat: dict[str, Any], stage_number: int
) -> list[Issue]:
    issues: list[Issue] = []
    threat_id = str(threat.get("id"))
    derivations = graph.current_outgoing(threat_id, {"DERIVED_FROM"})
    targets = graph.current_outgoing(threat_id, {"TARGETS", "AFFECTS"})
    responses = graph.current_outgoing(threat_id, RESPONSE_RELATIONS)
    trackers = graph.current_outgoing(threat_id, {"TRACKED_BY"})

    if not derivations:
        issues.append(
            Issue("GAP", "unsupported-threat", f"threat {threat_id} has no DERIVED_FROM evidence")
        )
    if not targets:
        issues.append(Issue("GAP", "untargeted-threat", f"threat {threat_id} has no TARGETS edge"))
    response_kinds = {edge.get("relation") for edge in responses}
    if stage_number >= 3:
        if not response_kinds:
            issues.append(Issue("GAP", "missing-response", f"threat {threat_id} has no response"))
        elif len(response_kinds) > 1:
            issues.append(
                Issue(
                    "GAP",
                    "multiple-responses",
                    f"threat {threat_id} mixes response classes: {', '.join(sorted(response_kinds))}",
                )
            )
        if not trackers:
            issues.append(
                Issue("GAP", "untracked-threat", f"threat {threat_id} has no TRACKED_BY item")
            )

    if stage_number >= 3 and response_kinds == {"MITIGATED_BY"}:
        for response in responses:
            control_id = str(response.get("target"))
            control = graph.node_by_id.get(control_id, {})
            if not control.get("owner"):
                issues.append(
                    Issue(
                        "GAP",
                        "ownerless-control",
                        f"mitigation {control_id} for {threat_id} has no owner",
                    )
                )
            if not has_verification_path(graph, control_id):
                issues.append(
                    Issue(
                        "GAP",
                        "untested-mitigation",
                        f"mitigation {control_id} for {threat_id} has no path to a test",
                    )
                )
    elif stage_number >= 3 and response_kinds == {"ELIMINATED_BY"}:
        for response in responses:
            target_id = str(response.get("target"))
            target = graph.node_by_id.get(target_id, {})
            if not target.get("owner"):
                issues.append(
                    Issue(
                        "GAP",
                        "ownerless-elimination",
                        f"elimination {target_id} for {threat_id} has no owner",
                    )
                )
            if not has_verification_path(graph, target_id):
                issues.append(
                    Issue(
                        "GAP",
                        "untested-elimination",
                        f"elimination {target_id} for {threat_id} has no path to a test",
                    )
                )
    elif stage_number >= 3 and response_kinds == {"ACCEPTED_BY"}:
        for response in responses:
            decision_id = str(response.get("target"))
            decision = graph.node_by_id.get(decision_id, {})
            properties = decision.get("properties")
            properties = properties if isinstance(properties, dict) else {}
            missing = [
                field
                for field in ("rationale", "decision_maker", "decided_at")
                if not properties.get(field)
            ]
            if missing:
                issues.append(
                    Issue(
                        "GAP",
                        "incomplete-acceptance",
                        f"acceptance {decision_id} for {threat_id} lacks {', '.join(missing)}",
                    )
                )
            if decision.get("status") != "accepted":
                issues.append(
                    Issue(
                        "GAP",
                        "acceptance-status",
                        f"acceptance decision {decision_id} is {decision.get('status')!r}, not 'accepted'",
                    )
                )
    elif stage_number >= 3 and response_kinds == {"TRANSFERRED_TO"}:
        for response in responses:
            target_id = str(response.get("target"))
            target = graph.node_by_id.get(target_id, {})
            edge_properties = response.get("properties")
            edge_properties = edge_properties if isinstance(edge_properties, dict) else {}
            target_properties = target.get("properties")
            target_properties = target_properties if isinstance(target_properties, dict) else {}
            receiving_party = (
                target.get("label")
                if target.get("type") == "actor"
                else target_properties.get("receiving_party")
            )
            transferred_control = edge_properties.get(
                "transferred_control"
            ) or target_properties.get("transferred_control")
            if not receiving_party:
                issues.append(
                    Issue(
                        "GAP",
                        "missing-transfer-party",
                        f"transfer {target_id} for {threat_id} has no receiving party",
                    )
                )
            if not transferred_control:
                issues.append(
                    Issue(
                        "GAP",
                        "missing-transfer-control",
                        f"transfer {target_id} for {threat_id} names no concrete transferred control",
                    )
                )
    return issues


def has_verification_path(graph: ModelGraph, node_id: str) -> bool:
    if graph.current_outgoing(node_id, {"VERIFIED_BY"}):
        return True
    for edge in graph.current_outgoing(node_id, {"SATISFIES"}):
        requirement_id = str(edge.get("target"))
        if graph.current_outgoing(requirement_id, {"VERIFIED_BY"}):
            return True
    return False


def print_issues(issues: list[Issue]) -> None:
    if not issues:
        print("OK: no issues found")
        return
    order = {"ERROR": 0, "GAP": 1, "WARNING": 2}
    for issue in sorted(issues, key=lambda item: (order.get(item.level, 9), item.code, item.message)):
        print(f"{issue.level} [{issue.code}] {issue.message}")
    counts = defaultdict(int)
    for issue in issues:
        counts[issue.level] += 1
    summary = ", ".join(f"{counts[level]} {level.lower()}" for level in ("ERROR", "GAP", "WARNING") if counts[level])
    print(f"Summary: {summary}")


def issue_exit_code(issues: list[Issue]) -> int:
    if any(issue.level == "ERROR" for issue in issues):
        return EXIT_ERROR
    if any(issue.level == "GAP" for issue in issues):
        return EXIT_GAP
    return EXIT_OK


def print_trace(graph: ModelGraph, node_id: str) -> int:
    node = graph.node_by_id.get(node_id)
    if node is None:
        print(f"unknown node {node_id!r}", file=sys.stderr)
        return EXIT_USAGE
    print(f"{node_id} [{node.get('type')}] {node.get('label')}")
    print("Provenance:")
    for episode_id in node.get("provenance", []):
        episode = graph.episode_by_id.get(episode_id, {})
        locator = f" ({episode.get('locator')})" if episode.get("locator") else ""
        kind = f"[{episode.get('type')}] " if episode.get("type") else ""
        print(f"  {episode_id}: {kind}{episode.get('summary', '<missing>')}{locator}")

    print("Trace:")
    queue: deque[tuple[str, list[str]]] = deque([(node_id, [node_id])])
    seen_edges: set[str] = set()
    printed = False
    while queue:
        current_id, path = queue.popleft()
        if len(path) > 5:
            continue
        candidates = graph.current_outgoing(current_id, TRACE_RELATIONS)
        candidates += graph.current_incoming(current_id, {"SUPPORTS", "CONTRADICTS"})
        for edge in candidates:
            edge_id = str(edge.get("id"))
            if edge_id in seen_edges:
                continue
            seen_edges.add(edge_id)
            if edge.get("source") == current_id:
                next_id = str(edge.get("target"))
                arrow = f"-{edge.get('relation')}->"
            else:
                next_id = str(edge.get("source"))
                arrow = f"<-{edge.get('relation')}-"
            next_node = graph.node_by_id.get(next_id, {})
            print(f"  {current_id} {arrow} {next_id} [{next_node.get('type')}] {next_node.get('label')}")
            printed = True
            if next_id not in path:
                queue.append((next_id, path + [next_id]))
    if not printed:
        print("  <no trace edges>")
    return EXIT_OK


def print_impact(graph: ModelGraph, node_id: str) -> int:
    if node_id not in graph.node_by_id:
        print(f"unknown node {node_id!r}", file=sys.stderr)
        return EXIT_USAGE
    affected = graph.dependents(node_id)
    print(f"Impact of changing {node_id}:")
    if not affected:
        print("  <no current dependents>")
        return EXIT_OK
    for affected_id in sorted(affected):
        node = graph.node_by_id.get(affected_id, {})
        print(f"  {affected_id} [{node.get('type')}] {node.get('label')}")
        if node.get("type") == "threat":
            for edge in graph.current_outgoing(affected_id, RESPONSE_RELATIONS | {"TRACKED_BY"}):
                target_id = str(edge.get("target"))
                target = graph.node_by_id.get(target_id, {})
                print(
                    f"    -{edge.get('relation')}-> {target_id} "
                    f"[{target.get('type')}] {target.get('label')}"
                )
    return EXIT_OK


# --- DFD projection -------------------------------------------------------
#
# The DFD is generated from the graph so the diagram cannot drift from the
# model it is supposed to depict. Conventions follow references/dfd-mermaid.md:
# rectangle external entities, rounded processes, cylinder stores, one dashed
# subgraph per trust zone, three-field zone labels.

MERMAID_SHAPES = {
    "actor": '{id}["{label}"]',
    "component": '{id}("{label}")',
    "data_store": '{id}[("{label}")]',
}


def mermaid_label(text: Any) -> str:
    return str(text if text is not None else "").replace('"', "'").strip()


def mermaid_id(node_id: str, used: dict[str, str]) -> str:
    if node_id in used:
        return used[node_id]
    safe = re.sub(r"[^A-Za-z0-9_]", "_", node_id)
    if not safe or not safe[0].isalpha():
        safe = f"n_{safe}"
    candidate = safe
    suffix = 2
    while candidate in used.values():
        candidate = f"{safe}_{suffix}"
        suffix += 1
    used[node_id] = candidate
    return candidate


def zone_label(boundary: dict[str, Any]) -> str:
    properties = boundary.get("properties")
    properties = properties if isinstance(properties, dict) else {}
    fields = [
        properties.get("owner"),
        properties.get("environment") or properties.get("environment_type"),
        properties.get("trust") or properties.get("trust_level"),
    ]
    present = [mermaid_label(field) for field in fields if field]
    if present:
        return " | ".join(present)
    return mermaid_label(boundary.get("label"))


def render_mermaid(graph: ModelGraph, direction: str = "LR") -> str:
    boundaries = {
        str(node["id"]): node
        for node in graph.nodes
        if graph.current(node) and node.get("type") == "trust_boundary"
    }
    elements = [
        node
        for node in graph.nodes
        if graph.current(node) and node.get("type") in DFD_ELEMENT_TYPES
    ]

    zone_of: dict[str, str | None] = {}
    for element in elements:
        element_id = str(element["id"])
        located = [
            str(edge.get("target"))
            for edge in graph.current_outgoing(element_id, {"LOCATED_IN"})
            if str(edge.get("target")) in boundaries
        ]
        if located:
            zone_of[element_id] = located[0]
            continue
        properties = element.get("properties")
        properties = properties if isinstance(properties, dict) else {}
        declared = properties.get("trust_zone")
        match = next(
            (
                boundary_id
                for boundary_id, boundary in boundaries.items()
                if declared and declared in (boundary_id, boundary.get("label"))
            ),
            None,
        )
        zone_of[element_id] = match

    parent: dict[str, str] = {}
    for edge in graph.edges:
        if not graph.current(edge) or edge.get("relation") != "CONTAINS":
            continue
        source_id, target_id = str(edge.get("source")), str(edge.get("target"))
        if source_id in boundaries and target_id in boundaries:
            parent[target_id] = source_id
    children: dict[str | None, list[str]] = defaultdict(list)
    for boundary_id in boundaries:
        children[parent.get(boundary_id)].append(boundary_id)

    used_ids: dict[str, str] = {}
    lines = [f"flowchart {direction}"]

    def declare(element: dict[str, Any], indent: str) -> None:
        element_id = str(element["id"])
        template = MERMAID_SHAPES[str(element.get("type"))]
        lines.append(
            indent
            + template.format(
                id=mermaid_id(element_id, used_ids),
                label=mermaid_label(element.get("label")),
            )
        )

    def emit_zone(boundary_id: str, depth: int) -> None:
        indent = "    " * (depth + 1)
        boundary = boundaries[boundary_id]
        lines.append(
            f'{indent}subgraph {mermaid_id(boundary_id, used_ids)}["{zone_label(boundary)}"]'
        )
        for element in elements:
            if zone_of.get(str(element["id"])) == boundary_id:
                declare(element, indent + "    ")
        for child_id in sorted(children.get(boundary_id, [])):
            emit_zone(child_id, depth + 1)
        lines.append(f"{indent}end")

    for boundary_id in sorted(children.get(None, [])):
        emit_zone(boundary_id, 0)

    unzoned = [element for element in elements if zone_of.get(str(element["id"])) is None]
    if unzoned:
        lines.append("    %% Unzoned elements — `analyze` reports these as unzoned-element gaps.")
        for element in unzoned:
            declare(element, "    ")

    flow_lines: list[str] = []
    for node in graph.nodes:
        if not graph.current(node) or node.get("type") != "data_flow":
            continue
        flow_id = str(node["id"])
        origins = graph.current_outgoing(flow_id, {"ORIGINATES_AT"})
        destinations = graph.current_outgoing(flow_id, {"TERMINATES_AT"})
        if len(origins) != 1 or len(destinations) != 1:
            continue
        properties = node.get("properties")
        properties = properties if isinstance(properties, dict) else {}
        label = mermaid_label(node.get("label"))
        protocol = mermaid_label(properties.get("protocol"))
        if protocol:
            label = f"{label} ({protocol})" if label else protocol
        flow_lines.append(
            f'    {mermaid_id(str(origins[0].get("target")), used_ids)} '
            f'-- "{label}" --> '
            f'{mermaid_id(str(destinations[0].get("target")), used_ids)}'
        )
    if flow_lines:
        lines.append("")
        lines.extend(flow_lines)

    if boundaries:
        lines.append("")
        lines.append("    classDef tb fill:none,stroke:#888,stroke-dasharray: 5 5")
        lines.append(
            "    class "
            + ",".join(mermaid_id(boundary_id, used_ids) for boundary_id in sorted(boundaries))
            + " tb"
        )
    return "\n".join(lines)


def print_mermaid(graph: ModelGraph, direction: str) -> int:
    print(render_mermaid(graph, direction))
    return EXIT_OK


def self_test() -> int:
    example_path = Path(__file__).resolve().parent.parent / "assets" / "model-graph-example.json"
    try:
        baseline = load_graph(example_path)
    except ValueError as exc:
        print(f"FAIL: cannot load example graph: {exc}")
        return 1

    failures: list[str] = []
    structural = validate(baseline)
    if any(issue.level == "ERROR" for issue in structural):
        failures.append("example graph has structural errors")
    # The example is a mid-flight design-time model: it must be structurally
    # sound, and its only gap must be the open assumption it honestly carries.
    gap_codes = {
        issue.code for issue in analyze(baseline, "q4") if issue.level in {"ERROR", "GAP"}
    }
    if gap_codes != {"open-assumption"}:
        failures.append(f"example graph q4 gaps changed: {sorted(gap_codes)}")
    if "T2" not in render_mermaid(baseline) and "subgraph" not in render_mermaid(baseline):
        failures.append("mermaid projection produced no subgraphs")

    cases: list[tuple[str, dict[str, Any], str, str]] = []

    no_response = copy.deepcopy(baseline.data)
    no_response["edges"] = [
        edge
        for edge in no_response["edges"]
        if not (edge.get("source") == "T1" and edge.get("relation") == "MITIGATED_BY")
    ]
    cases.append(("missing response", no_response, "q3", "missing-response"))

    no_evidence = copy.deepcopy(baseline.data)
    no_evidence["edges"] = [
        edge
        for edge in no_evidence["edges"]
        if not (edge.get("source") == "T1" and edge.get("relation") == "DERIVED_FROM")
    ]
    cases.append(("unsupported threat", no_evidence, "q2", "unsupported-threat"))

    contradiction = copy.deepcopy(baseline.data)
    contradiction["edges"].append(
        {
            "id": "E999",
            "source": "OBS2",
            "relation": "CONTRADICTS",
            "target": "ASM1",
            "status": "active",
            "confidence": "high",
            "provenance": ["EP3"],
        }
    )
    cases.append(("active contradiction", contradiction, "q4", "active-contradiction"))

    dangling = copy.deepcopy(baseline.data)
    dangling["edges"][0]["target"] = "MISSING"
    cases.append(("dangling endpoint", dangling, "q1", "missing-endpoint"))

    incomplete_acceptance = copy.deepcopy(baseline.data)
    incomplete_acceptance["edges"] = [
        edge
        for edge in incomplete_acceptance["edges"]
        if not (edge.get("source") == "T1" and edge.get("relation") == "MITIGATED_BY")
    ]
    incomplete_acceptance["nodes"].append(
        {
            "id": "D1",
            "type": "decision",
            "label": "Accept session replay risk",
            "statement": "The team accepts T1.",
            "status": "accepted",
            "confidence": "confirmed",
            "provenance": ["EP5"],
        }
    )
    incomplete_acceptance["edges"].append(
        {
            "id": "E998",
            "source": "T1",
            "relation": "ACCEPTED_BY",
            "target": "D1",
            "status": "active",
            "confidence": "confirmed",
            "provenance": ["EP5"],
        }
    )
    cases.append(
        ("incomplete acceptance", incomplete_acceptance, "q3", "incomplete-acceptance")
    )

    incomplete_transfer = copy.deepcopy(baseline.data)
    incomplete_transfer["edges"] = [
        edge
        for edge in incomplete_transfer["edges"]
        if not (edge.get("source") == "T1" and edge.get("relation") == "MITIGATED_BY")
    ]
    incomplete_transfer["edges"].append(
        {
            "id": "E997",
            "source": "T1",
            "relation": "TRANSFERRED_TO",
            "target": "EE1",
            "status": "active",
            "confidence": "confirmed",
            "provenance": ["EP5"],
        }
    )
    cases.append(
        ("incomplete transfer", incomplete_transfer, "q3", "missing-transfer-control")
    )

    missing_protocol = copy.deepcopy(baseline.data)
    for node in missing_protocol["nodes"]:
        if node.get("id") == "F1":
            node["properties"].pop("protocol")
    cases.append(("missing flow protocol", missing_protocol, "q1", "flow-protocol"))

    missing_zone = copy.deepcopy(baseline.data)
    for node in missing_zone["nodes"]:
        if node.get("id") == "P1":
            node["properties"].pop("trust_zone")
    missing_zone["edges"] = [
        edge
        for edge in missing_zone["edges"]
        if not (edge.get("source") == "P1" and edge.get("relation") == "LOCATED_IN")
    ]
    cases.append(("missing element zone", missing_zone, "q1", "unzoned-element"))

    # Fabrication guards: the model must not be able to close a gap by
    # relabelling its own reasoning as evidence.
    inferred_observation = copy.deepcopy(baseline.data)
    for node in inferred_observation["nodes"]:
        if node.get("id") == "OBS1":
            node["provenance"] = ["EP4"]
    cases.append(
        ("inference relabelled as observation", inferred_observation, "q1", "inference-as-observation")
    )

    inferred_validation = copy.deepcopy(baseline.data)
    for node in inferred_validation["nodes"]:
        if node.get("id") == "ASM2":
            node["status"] = "validated"
            node["provenance"] = ["EP4"]
    cases.append(
        ("assumption validated by inference", inferred_validation, "q4", "inference-as-evidence")
    )

    unearned_verified = copy.deepcopy(baseline.data)
    for node in unearned_verified["nodes"]:
        if node.get("id") == "SR-002":
            node["status"] = "verified"
    cases.append(
        ("requirement verified before its test", unearned_verified, "q3", "unearned-verified-status")
    )

    bad_revision = copy.deepcopy(baseline.data)
    for node in bad_revision["nodes"]:
        if node.get("id") == "ASM2":
            node["id"] = "ASM2.v2"
    cases.append(("revision without artifact_id", bad_revision, "q1", "version-artifact-id"))

    for name, data, stage, expected_code in cases:
        graph = ModelGraph(data)
        issues = validate(graph) + analyze(graph, stage)
        if not any(issue.code == expected_code for issue in issues):
            failures.append(f"{name} did not report {expected_code}")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print(f"OK: {len(cases) + 3} model-graph checks passed")
    return EXIT_OK


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("graph", type=Path)
    analyze_parser = subparsers.add_parser("analyze")
    analyze_parser.add_argument("graph", type=Path)
    analyze_parser.add_argument(
        "--stage",
        choices=("q1", "q2", "q3", "q4"),
        default="q4",
        help="activate checks required by this Four Question Framework stage",
    )
    trace_parser = subparsers.add_parser("trace")
    trace_parser.add_argument("graph", type=Path)
    trace_parser.add_argument("node_id")
    impact_parser = subparsers.add_parser("impact")
    impact_parser.add_argument("graph", type=Path)
    impact_parser.add_argument("node_id")
    mermaid_parser = subparsers.add_parser(
        "mermaid", help="project the current graph as a DFD"
    )
    mermaid_parser.add_argument("graph", type=Path)
    mermaid_parser.add_argument("--direction", choices=("LR", "TD"), default="LR")
    subparsers.add_parser("self-test")
    args = parser.parse_args()

    if args.command == "self-test":
        return self_test()

    try:
        graph = load_graph(args.graph)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_USAGE

    structural_issues = validate(graph)
    if args.command == "validate":
        print_issues(structural_issues)
        return issue_exit_code(structural_issues)
    if args.command == "analyze":
        issues = structural_issues + analyze(graph, args.stage)
        print_issues(issues)
        return issue_exit_code(issues)
    if any(issue.level == "ERROR" for issue in structural_issues):
        print_issues(structural_issues)
        return EXIT_ERROR
    if args.command == "trace":
        return print_trace(graph, args.node_id)
    if args.command == "mermaid":
        return print_mermaid(graph, args.direction)
    return print_impact(graph, args.node_id)


if __name__ == "__main__":
    sys.exit(main())
