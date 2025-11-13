# 总体目标
构建一个可配置、可扩展、支持热加载的三层本体架构系统（知识图谱层/操作规则层/推演层），通过事件总线进行松耦合通信，使用工厂解析 JSON 配置动态生成节点、关系、方法（动作）、规则与编排，同时提供完整测试与示例配置。

## 目录结构
- 根文件：`ontology_core.py`（核心接口与抽象基类）
- 分层结构：
  - `layers/Semantic/`：`semantic.py`、`node.py`、`relation.py`、`persistence.py`、`query.py`
  - `layers/Schedule/`：`schedule.py`、`action.py`、`rule.py`、`plans/`（`sequential.py`、`parallel.py`、`conditional.py`）
  - `layers/Simulation/`：`simulation.py`、`snapshot.py`
  - `communication/`：`message_bus.py`、`event_bus.py`
  - `factories/`：`object_factory.py`、`config_validator.py`、`hot_reload.py`
  - 扩展目录（供用户编写方法/规则）：`extensions/actions/`、`extensions/rules/`
  - 测试与样例：`tests/test_ontology.py`、`sample_config.json`

## 核心接口（ontology_core.py）
- `MessageBus`（抽象基类）：`subscribe(event_type, callback)`、`publish(event_type, message)`、`unsubscribe(token)`
- 标准消息格式 `Message`：`{sender: str, receiver: Optional[str], message_type: str, payload: dict}`
- `NodeLike`/`RelationLike` 协议：统一 ID、属性、标签与关系属性访问接口
- `Action`（抽象基类）：`from_config(cfg)`、`validate_input(data)`、`execute(context)`、`validate_output(result)`
- `Rule`（抽象基类）：`from_config(cfg)`、`evaluate(context)`、`trigger(schedule, context)`
- `Schedule`（抽象基类）：`from_config(cfg, factory)`、`run(context)`、`on_event(message)`；编排策略通过组合 `Plan` 实现
- `Plan`（抽象基类）：`prepare(context)`、`run(context)`；具体实现：顺序/并行/条件
- `Simulation`（抽象基类）：`from_config(cfg, factory)`、`run()`、`snapshot()`、`history()`、`stream(output_fn)`

## 知识图谱层（Semantic）
- `Node`：`id: str`（使用 `uuid4` 生成）、`attributes: dict[str, Any]`、`labels: set[str]`
- `Relation`：`source_id: str`、`target_id: str`、`type: str`、`weight: float`、`directed: bool`、`attributes: dict`
- `Semantic`：容器，保存 `nodes: Dict[str, Node]` 与 `relations: List[Relation]`
  - 查询：按标签/属性过滤、邻接查询、`bfs(start_id)`、`dfs(start_id)`
  - 持久化：`save_to_json(path)`、`load_from_json(path)`（结构化 JSON）
  - 事件：变更（增删改）时 `publish` 到总线供其他层订阅

## 操作规则层（Schedule）
- `Action` 抽象：一个类对应一个方法；支持动态加载（详见“动态对象生成”）
  - 输入/输出验证：最小依赖，使用类型注解与手写校验（避免外部库）
  - 执行：允许同步或异步；编排层自动检测 `inspect.iscoroutinefunction`
- `Rule` 抽象：`evaluate(context)` 返回布尔；`trigger(schedule, context)` 触发动作或计划
- 编排策略 `Plan`：
  - 顺序：依次执行动作，支持失败策略（继续/中断）
  - 并行：使用 `asyncio` 并发或 `ThreadPoolExecutor`（当动作为同步）
  - 条件：`if-elif-else` 分支选择不同子计划
- `Schedule` 容器：
  - 管理所有动态加载的 `Action`/`Rule`，提供索引与查询
  - 接收总线事件以调整计划或记录审计日志

## 推演层（Simulation）
- 管理推演过程：
  - 状态快照：包括 `Semantic` 子集（如关键节点与关系）与 `Schedule` 运行态（已执行/待执行、结果）
  - 历史记录：每步执行的时间戳、输入/输出、触发的规则与消息
  - 实时输出：通过总线订阅并调用 `stream(output_fn)` 将过程打印或推送到 UI/日志
- 执行模型：
  - 读取编排计划并驱动动作执行，周期性产生快照，发布阶段性事件（如 `simulation.step`, `simulation.completed`）

## 层间通信
- `EventDrivenBus`：
  - 观察者模式：`event_type -> List[callback]`
  - `publish(event_type, message)` 异步/同步可配置；返回分发统计
  - 订阅令牌（供取消订阅）与简单过滤（按 `receiver` 或标签）
- 消息标准：
  ```json
  {
    "sender": "layers/Schedule",
    "receiver": "layers/Simulation",
    "message_type": "simulation.step",
    "payload": {"plan": "sequential", "step": 3, "result": {}}
  }
  ```

## 动态对象生成（ObjectFactory）
- JSON 配置解析：`load_config(path)` → `validate(cfg)` → `transform(cfg)`
- 工厂方法：
  - `create_nodes(cfg)` / `create_relations(cfg)` → `Semantic`
  - `create_action(cfg_action)`：根据 `module` + `class` + `args` 动态加载并实例化
  - `create_rule(cfg_rule)`：同上
  - `create_schedule(cfg_schedule)`：解析计划树并组合 `Plan`（顺序/并行/条件）
  - `create_simulation(cfg_sim)`：组装 `Simulation` 容器
- 动态加载细节：
  - 使用 `importlib.util.spec_from_file_location` + `module_from_spec` 加载任意文件路径
  - 校验：类是否继承 `Action`/`Rule`；是否实现 `from_config` 与必要方法
  - 安全：限制可加载目录为 `extensions/` 白名单；记录加载审计日志
- 热加载：
  - `hot_reload.py` 提供文件轮询 watcher（避免外部依赖），检测 `mtime` 变化→重新解析配置并替换实例；保证原子性（双缓冲切换）

## 配置文件与示例（sample_config.json）
- 顶层结构：
  ```json
  {
    "semantic": {
      "nodes": [{"id": "n1", "labels": ["Person"], "attributes": {"name": "Alice"}}],
      "relations": [{"source": "n1", "target": "n2", "type": "KNOWS", "weight": 0.8, "directed": true}]
    },
    "schedule": {
      "actions": [
        {
          "name": "ComputeRisk",
          "module": "extensions/actions/compute_risk.py",
          "class": "ComputeRisk",
          "input_schema": {"node_id": "str"},
          "output_schema": {"risk": "float"},
          "args": {"threshold": 0.5}
        }
      ],
      "rules": [
        {
          "name": "HighRiskRule",
          "module": "extensions/rules/high_risk_rule.py",
          "class": "HighRiskRule",
          "args": {"min_risk": 0.7},
          "on_true": {"action": "AlertAction"},
          "on_false": null
        }
      ],
      "plan": {
        "type": "sequential",
        "steps": [
          {"action": "ComputeRisk", "with": {"node_id": "n1"}},
          {"type": "conditional", "condition_rule": "HighRiskRule", "then": [{"action": "AlertAction"}], "else": []}
        ]
      }
    },
    "simulation": {"snapshot_interval_ms": 200}
  }
  ```
- 约定：所有 `actions`/`rules` 对应一个类一个文件；必须实现 `from_config(cfg)` 与所需方法

## 输入验证与日志
- 验证：对配置字段做类型与必填校验；对动作输入/输出按 `*_schema` 做最小校验
- 日志：统一 `logging`，模块级 logger，关键动作与加载过程写入审计；支持设置日志级别与输出到文件
- 类型注解：所有公共方法提供类型注解与 docstring

## 测试计划（tests/test_ontology.py）
- 配置加载测试：
  - 加载 `sample_config.json`，验证节点/关系/动作/规则数量与类型
  - 动态加载合法/非法类（目录白名单、抽象继承、方法存在）
- 层间通信测试：
  - 订阅/发布消息；校验回调被触发与消息内容
- 推演流程测试：
  - 顺序/并行/条件计划执行；生成快照与历史；规则触发动作
  - 实时输出：订阅 `simulation.*` 事件并断言输出

## 实施步骤（里程碑）
1. 基础骨架：`ontology_core.py` 抽象、`EventDrivenBus`、`Semantic`（节点/关系/查询/持久化）
2. 动态加载：`ObjectFactory` + `config_validator` + 白名单与审计日志；完成 `Action`/`Rule` 动态生成
3. 编排与并发：`Plan`（顺序/并行/条件）与 `Schedule` 容器；支持同步/异步动作
4. 推演容器：`Simulation`（快照/历史/实时输出），与总线整合
5. 热加载：文件轮询与原子替换；新增测试覆盖
6. 样例与测试：编写 `extensions/actions` 与 `extensions/rules` 示例类、`sample_config.json`、`tests/test_ontology.py` 并通过测试

## 关键设计选择
- 无外部依赖实现验证与热加载，保证可运行性与可维护性
- 每个方法一个类，严格接口约束与动态加载校验，方便统一管理与查询（由 `Schedule` 提供索引）
- 事件总线驱动层间通信，推演层订阅执行过程实现实时输出

请确认以上计划；确认后我将按里程碑逐步实现并配套测试与示例。