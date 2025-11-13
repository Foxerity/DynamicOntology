from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Protocol, Set, Tuple


@dataclass
class Message:
    """标准消息格式。

    sender: 发送方标识
    receiver: 接收方标识，可为空表示广播
    message_type: 事件类型
    payload: 载荷字典
    """

    sender: str
    receiver: Optional[str]
    message_type: str
    payload: Dict[str, Any]


class MessageBus(ABC):
    """通信总线抽象基类。"""

    @abstractmethod
    def subscribe(self, event_type: str, callback: Callable[[Message], None]) -> str:
        """订阅指定事件类型并返回订阅令牌。"""

    @abstractmethod
    def unsubscribe(self, token: str) -> None:
        """取消订阅。"""

    @abstractmethod
    def publish(self, event_type: str, message: Message) -> int:
        """发布事件并返回分发的回调数量。"""


class Node(Protocol):
    """节点访问协议。"""

    id: str
    attributes: Dict[str, Any]
    labels: Set[str]


class Relation(Protocol):
    """关系访问协议。"""

    source_id: str
    target_id: str
    type: str
    weight: float
    directed: bool
    attributes: Dict[str, Any]


class Action(ABC):
    """可执行动作抽象类。一个类对应一个方法。"""

    @classmethod
    @abstractmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "Action":
        """根据配置创建实例。"""

    @abstractmethod
    def validate_input(self, data: Dict[str, Any]) -> None:
        """校验输入。"""

    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Any:
        """执行动作并返回结果。"""

    @abstractmethod
    def validate_output(self, result: Any) -> None:
        """校验输出。"""


class Rule(ABC):
    """业务规则抽象类。"""

    @classmethod
    @abstractmethod
    def from_config(cls, cfg: Dict[str, Any]) -> "Rule":
        """根据配置创建实例。"""

    @abstractmethod
    def evaluate(self, context: Dict[str, Any]) -> bool:
        """根据上下文判断条件。"""

    @abstractmethod
    def trigger(self, schedule: "Schedule", context: Dict[str, Any]) -> None:
        """在条件满足时触发动作或计划。"""


class Plan(ABC):
    """编排计划抽象类。"""

    @classmethod
    @abstractmethod
    def from_config(cls, cfg: Dict[str, Any], schedule: "Schedule") -> "Plan":
        """根据配置创建计划。"""

    @abstractmethod
    def prepare(self, context: Dict[str, Any]) -> None:
        """执行前准备。"""

    @abstractmethod
    def run(self, context: Dict[str, Any]) -> List[Tuple[str, Any]]:
        """运行计划并返回步骤结果列表。"""


class Schedule(ABC):
    """操作容器与编排入口。"""

    @classmethod
    @abstractmethod
    def from_config(cls, cfg: Dict[str, Any], factory: "ObjectFactoryProto") -> "Schedule":
        """根据配置创建调度器。"""

    @abstractmethod
    def run(self, context: Dict[str, Any]) -> List[Tuple[str, Any]]:
        """执行编排并返回结果列表。"""

    @abstractmethod
    def on_event(self, message: Message) -> None:
        """处理事件。"""

    @abstractmethod
    def get_action(self, name: str) -> Action:
        """按名称获取动作。"""

    @abstractmethod
    def get_rule(self, name: str) -> Rule:
        """按名称获取规则。"""

    @abstractmethod
    def visualize(self) -> None:
        """输出调度器的可视化信息。"""


class Simulation(ABC):
    """推演容器。"""

    @classmethod
    @abstractmethod
    def from_config(cls, cfg: Dict[str, Any], factory: "ObjectFactoryProto") -> "Simulation":
        """根据配置创建推演。"""

    @abstractmethod
    def attach(self, semantic: Any, schedule: Any) -> None:
        """挂载语义层与编排层。"""

    def __call__(self, semantic: Any, schedule: Any) -> "Simulation":
        """函数式挂载语义层与编排层。"""
        self.attach(semantic, schedule)
        return self

    @abstractmethod
    def run(self) -> None:
        """运行推演。"""

    @abstractmethod
    def snapshot(self) -> Dict[str, Any]:
        """获取当前快照。"""

    @abstractmethod
    def history(self) -> List[Dict[str, Any]]:
        """获取历史记录。"""

    @abstractmethod
    def stream(self, output_fn: Callable[[Message], None]) -> None:
        """订阅并实时输出推演过程。"""

    @abstractmethod
    def visualize(self) -> None:
        """输出推演容器的可视化信息。"""


class ObjectFactoryProto(Protocol):
    """对象工厂协议。"""
    bus = None

    def create_nodes(self, cfg: Dict[str, Any]) -> Iterable[Node]:
        """根据配置创建节点。"""

    def create_relations(self, cfg: Dict[str, Any]) -> Iterable[Relation]:
        """根据配置创建关系。"""

    def create_action(self, cfg_action: Dict[str, Any]) -> Action:
        """根据配置创建动作。"""

    def create_rule(self, cfg_rule: Dict[str, Any]) -> Rule:
        """根据配置创建规则。"""

    def create_schedule(self, cfg_schedule: Dict[str, Any]) -> Schedule:
        """根据配置创建调度器。"""

    def create_simulation(self, cfg_sim: Dict[str, Any]) -> Simulation:
        """根据配置创建推演。"""
