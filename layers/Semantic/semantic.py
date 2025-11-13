from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional, Set

from communication.event_bus import EventDrivenBus
from ontology_core import Message, ObjectFactoryProto
from layers.Semantic.node import Node
from layers.Semantic.relation import Relation

logger = logging.getLogger(__name__)


class Semantic:
    """本体容器，管理节点与关系并提供查询、遍历与持久化。"""

    def __init__(self, bus: Optional[EventDrivenBus] = None) -> None:
        self._nodes: Dict[str, Node] = {}
        self._relations: List[Relation] = []
        self._bus = bus

    @classmethod
    def from_config(cls, cfg: Dict[str, Any], factory: ObjectFactoryProto) -> "Semantic":
        inst = cls(bus=factory.bus)
        for n in factory.create_nodes(cfg):
            inst.add_node(n)
        for r in factory.create_relations(cfg):
            inst.add_relation(r)
        return inst

    def add_node(self, node: Node) -> None:
        """添加节点。"""
        self._nodes[node.id] = node
        self.publish("semantic.node_added", {"node_id": node.id})

    def add_relation(self, relation: Relation) -> None:
        """添加关系。"""
        self._relations.append(relation)
        self.publish(
            "semantic.relation_added",
            {"source": relation.source_id, "target": relation.target_id, "type": relation.type},
        )

    def get_node(self, node_id: str) -> Optional[Node]:
        """获取节点。"""
        return self._nodes.get(node_id)

    def neighbors(self, node_id: str) -> List[str]:
        """获取邻居节点 ID 列表。"""
        ids: Set[str] = set()
        for r in self._relations:
            if r.source_id == node_id:
                ids.add(r.target_id)
            if not r.directed and r.target_id == node_id:
                ids.add(r.source_id)
        return list(ids)

    def query_nodes_by_label(self, label: str) -> List[Node]:
        """按标签查询节点。"""
        return [n for n in self._nodes.values() if label in n.labels]

    def query_nodes_by_attr(self, key: str, value: Any) -> List[Node]:
        """按属性查询节点。"""
        return [n for n in self._nodes.values() if n.attributes.get(key) == value]

    def bfs(self, start_id: str) -> List[str]:
        """广度优先遍历返回访问序列。"""
        visited: Set[str] = set()
        order: List[str] = []
        queue: List[str] = [start_id]
        while queue:
            nid = queue.pop(0)
            if nid in visited:
                continue
            visited.add(nid)
            order.append(nid)
            queue.extend([x for x in self.neighbors(nid) if x not in visited])
        return order

    def dfs(self, start_id: str) -> List[str]:
        """深度优先遍历返回访问序列。"""
        visited: Set[str] = set()
        order: List[str] = []

        def _dfs(nid: str) -> None:
            if nid in visited:
                return
            visited.add(nid)
            order.append(nid)
            for x in self.neighbors(nid):
                _dfs(x)

        _dfs(start_id)
        return order

    def save_to_json(self, path: str) -> None:
        """保存到 JSON 文件。"""
        data = {
            "nodes": [
                {"id": n.id, "attributes": n.attributes, "labels": sorted(list(n.labels))}
                for n in self._nodes.values()
            ],
            "relations": [
                {
                    "source": r.source_id,
                    "target": r.target_id,
                    "type": r.type,
                    "weight": r.weight,
                    "directed": r.directed,
                    "attributes": r.attributes,
                }
                for r in self._relations
            ],
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_from_json(self, path: str) -> None:
        """从 JSON 文件加载。"""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._nodes.clear()
        self._relations.clear()
        for nc in data.get("nodes", []):
            node = Node(id=nc["id"], attributes=nc.get("attributes", {}), labels=set(nc.get("labels", [])))
            self.add_node(node)
        for rc in data.get("relations", []):
            rel = Relation(
                source_id=rc["source"],
                target_id=rc["target"],
                type=rc.get("type", "UNKNOWN"),
                weight=float(rc.get("weight", 1.0)),
                directed=bool(rc.get("directed", True)),
                attributes=rc.get("attributes", {}),
            )
            self.add_relation(rel)

    def publish(self, event_type: str, payload: Dict[str, Any]) -> None:
        if not self._bus:
            return
        msg = Message(sender="layers/Semantic", receiver=None, message_type=event_type, payload=payload)
        self._bus.publish(event_type, msg)

    def visualize(self, start_id: Optional[str] = None) -> None:
        """输出语义层的节点、关系及可选遍历信息。"""
        nodes = list(self._nodes.values())
        relations = list(self._relations)
        print(f"节点数: {len(nodes)}")
        for n in nodes:
            print(f"- 节点 {n.id} labels={sorted(list(n.labels))} attrs={n.attributes}")
        print(f"关系数: {len(relations)}")
        for r in relations:
            print(f"- 关系 {r.source_id} -[{r.type}]-> {r.target_id} w={r.weight} directed={r.directed}")
        if nodes:
            sid = start_id or nodes[0].id
            print(f"BFS({sid}): {self.bfs(sid)}")
            print(f"DFS({sid}): {self.dfs(sid)}")
