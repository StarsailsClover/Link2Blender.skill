# Link2Blender 套件架构设计 V2

## 架构哲学：核心服务 + 生态引导层

> **UBM** | Used alongside Link2Blender.skill, enabling your AI Agent to create Blender models, animations and game assets by manipulating the CLI and leveraging Rust Native screenshot capabilities.
>
> **LBD** | Connect your AI Agent to Blender to create models, animations and games for you.

---

## 1. 核心架构

### 1.1 双仓库职责分离

```
┌─────────────────────────────────────────────────────────────────────┐
│                         AI Agent 层                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │    Claude    │  │   Cursor     │  │    小跃      │             │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘             │
└─────────┼─────────────────┼─────────────────┼───────────────────────┘
          │                 │                 │
          │                 │                 │ (OpenClaw Protocol)
          │                 │                 ▼
          │                 │      ┌────────────────────┐
          │                 │      │    LBD (Skill)    │
          │                 │      │                   │
          │                 │      │ • 配置向导        │
          │                 │      │ • 使用教学        │
          │                 │      │ • 最佳实践        │
          │                 │      │ • 场景理解增强   │
          │                 │      │ • 错误诊断        │
          │                 │      └─────────┬─────────┘
          │                 │                │
          │                 │                │ "教我如何使用 UBM"
          │                 │                │ "帮我配置 Blender"
          │                 │                ▼
          │                 │      ┌────────────────────┐
          │                 └──────│     UBM (Core)    │
          │                        │                   │
          └────────────────────────│ • MCP Server      │
                                   │ • CLI Interface   │
                                   │ • Rust 截图       │
                                   │ • 所有功能 API    │
                                   └─────────┬─────────┘
                                             │
                                             │ CLI / Socket
                                             ▼
                                   ┌────────────────────┐
                                   │      Blender      │
                                   │  ┌────────────┐   │
                                   │  │  bpy API   │   │
                                   │  └────────────┘   │
                                   └────────────────────┘
```

### 1.2 职责定义

| 维度 | **UBM** (核心) | **LBD** (引导层) |
|------|----------------|------------------|
| **定位** | Universal Blender MCP Server | OpenClaw Skill 引导层 |
| **用户** | 所有 AI Agent (Claude/Cursor/GPT/小跃) | 仅小跃/OpenClaw 用户 |
| **功能** | 所有 Blender 操作 | 无直接操作，只"教"和"配置" |
| **通信** | CLI / TCP Socket / Stdio | OpenClaw Protocol |
| **截图** | Rust 原生高性能 | 调用 UBM 的截图功能 |
| **代码** | Python + Rust | Python |
| **MCP** | ✅ 原生 MCP Server | ❌ 不使用 MCP |

### 1.3 关键交互模式

**模式 1: UBM 直接调用 (Claude/Cursor/GPT)**
```
Claude ──MCP──► UBM ──CLI──► Blender
```

**模式 2: LBD 引导调用 (小跃)**
```
小跃 ──OpenClaw──► LBD ──教学/配置──► UBM ──CLI──► Blender
                                      ▲
                                      │
                               返回结果/截图
```

---

## 2. UBM (UniversalBlenderMCP) 设计

### 2.1 技术栈

| 组件 | 技术 | 理由 |
|------|------|------|
| 核心语言 | Python 3.10+ | MCP SDK 生态 |
| 截图引擎 | Rust + PyO3 | 高性能，跨平台 |
| MCP 框架 | FastMCP | 现代 Python MCP |
| CLI 框架 | Click / Typer | 友好的 CLI 体验 |
| 通信 | TCP Socket + Stdio | 双模式支持 |

### 2.2 架构层次

```
UBM/
├── src/
│   ├── server/                 # MCP Server 核心
│   │   ├── __init__.py
│   │   ├── mcp_server.py      # FastMCP 实例
│   │   ├── tools/             # MCP Tools 定义
│   │   │   ├── __init__.py
│   │   │   ├── primitives.py  # 基础几何体
│   │   │   ├── transform.py   # 变换操作
│   │   │   ├── materials.py   # 材质
│   │   │   ├── scene.py       # 场景管理
│   │   │   ├── modifiers.py   # 修改器
│   │   │   ├── animation.py   # 动画
│   │   │   └── io_ops.py      # 导入导出
│   │   ├── resources.py       # MCP Resources
│   │   └── prompts.py         # MCP Prompts
│   │
│   ├── cli/                    # CLI 接口
│   │   ├── __init__.py
│   │   ├── main.py            # 入口
│   │   ├── commands/          # 命令分组
│   │   │   ├── scene.py
│   │   │   ├── object.py
│   │   │   └── render.py
│   │   └── interactive.py     # 交互模式
│   │
│   ├── blender/                # Blender 通信
│   │   ├── __init__.py
│   │   ├── connector.py       # Blender 连接
│   │   ├── executor.py        # bpy 代码执行
│   │   └── watcher.py         # 文件/场景监听
│   │
│   └── rust_bridge/           # Rust 截图桥接
│       ├── __init__.py
│       ├── screenshot.py       # Python 封装
│       └── libubm.so/dll      # 编译后的 Rust lib
│
├── rust/                       # Rust 原生模块
│   ├── Cargo.toml
│   └── src/
│       ├── lib.rs             # PyO3 绑定
│       ├── screenshot.rs      # 高性能截图
│       └── platform/          # 平台特定代码
│           ├── windows.rs
│           ├── macos.rs
│           └── linux.rs
│
├── addon/                     # Blender 插件
│   ├── __init__.py
│   ├── server.py              # 内部 Socket Server
│   └── handlers.py            # 请求处理
│
└── tests/
    ├── unit/
    └── integration/
```

### 2.3 MCP Tools 设计

```python
# src/server/tools/primitives.py
from fastmcp import FastMCP
from typing import Tuple

mcp = FastMCP("universal-blender")

@mcp.tool()
def create_primitive(
    type: str,  # CUBE, SPHERE, CYLINDER, etc.
    name: str = None,
    location: Tuple[float, float, float] = (0, 0, 0),
    size: float = 1.0,
    segments: int = 32
) -> dict:
    """Create a primitive object in Blender.
    
    Args:
        type: Primitive type (CUBE, SPHERE, CYLINDER, CONE, TORUS, PLANE)
        name: Optional custom name for the object
        location: [x, y, z] coordinates
        size: Base size of the primitive
        segments: Segments for curved surfaces
    
    Returns:
        Object info including name, type, and transform
    """
    # 调用 Blender 执行
    result = blender_executor.execute(f"""
import bpy

bpy.ops.mesh.primitive_{type.lower()}_add(
    size={size},
    location={location}
)
obj = bpy.context.active_object
if "{name}":
    obj.name = "{name}"

return {{
    "name": obj.name,
    "type": obj.type,
    "location": list(obj.location),
    "id": obj.as_pointer()
}}
""")
    return result

@mcp.tool()
def transform_object(
    name: str,
    location: Tuple[float, float, float] = None,
    rotation: Tuple[float, float, float] = None,
    scale: Tuple[float, float, float] = None,
    relative: bool = False
) -> dict:
    """Transform an object in the scene.
    
    Only specified parameters will be modified.
    """
    # 实现...

@mcp.tool()
def capture_viewport(
    output_path: str = None,
    width: int = 1920,
    height: int = 1080,
    use_rust: bool = True  # 使用 Rust 高性能截图
) -> str:
    """Capture the current Blender viewport.
    
    Args:
        output_path: Where to save the screenshot (auto-generated if None)
        width: Screenshot width
        height: Screenshot height
        use_rust: Use native Rust screenshot for better performance
    
    Returns:
        Path to the saved screenshot
    """
    if use_rust:
        # 调用 Rust 截图
        from ..rust_bridge.screenshot import capture_blender_viewport
        return capture_blender_viewport(output_path, width, height)
    else:
        # 使用 Blender 内置渲染
        return blender_executor.capture_viewport(output_path, width, height)
```

### 2.4 CLI 设计

```bash
# 启动 MCP Server (stdio 模式，供 Claude Desktop 使用)
$ ubm serve

# 启动 MCP Server (TCP 模式)
$ ubm serve --port 9876

# 直接执行命令
$ ubm object create --type CUBE --name "MyCube" --location 0,0,0

# 交互模式
$ ubm shell
UBM> scene info
UBM> object create sphere --radius 2
UBM> render capture --output preview.png

# 执行 Python 脚本
$ ubm exec --file script.py

# 安装 Blender 插件
$ ubm install-addon

# 版本检查
$ ubm --version
```

### 2.5 Rust 截图模块

```rust
// rust/src/screenshot.rs
use pyo3::prelude::*;
use std::path::Path;

#[cfg(target_os = "windows")]
mod windows;
#[cfg(target_os = "macos")]
mod macos;
#[cfg(target_os = "linux")]
mod linux;

/// Capture Blender viewport using native OS APIs
#[pyfunction]
fn capture_blender_viewport(
    output_path: Option<String>,
    width: u32,
    height: u32,
) -> PyResult<String> {
    let path = output_path.unwrap_or_else(|| {
        format!("/tmp/blender_capture_{}.png", std::time::SystemTime::now())
    });
    
    #[cfg(target_os = "windows")]
    windows::capture_viewport(&path, width, height)?;
    
    #[cfg(target_os = "macos")]
    macos::capture_viewport(&path, width, height)?;
    
    #[cfg(target_os = "linux")]
    linux::capture_viewport(&path, width, height)?;
    
    Ok(path)
}

/// List all visible Blender windows
#[pyfunction]
fn list_blender_windows() -> PyResult<Vec<(u64, String)>> {
    // 返回窗口句柄和标题
    #[cfg(target_os = "windows")]
    return Ok(windows::find_blender_windows());
    // ...
}

#[pymodule]
fn ubm_rust(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(capture_blender_viewport, m)?)?;
    m.add_function(wrap_pyfunction!(list_blender_windows, m)?)?;
    Ok(())
}
```

---

## 3. LBD (Link2Blender.skill) 设计

### 3.1 定位与职责

**核心职责：让小跃学会使用 UBM**

| 功能 | 说明 | 示例 |
|------|------|------|
| **配置向导** | 帮助用户配置 UBM | "帮我安装和配置 UBM" |
| **使用教学** | 教 Agent 如何调用 UBM | "UBM 有哪些功能？" |
| **场景理解** | 调用 UBM 截图并理解 | "现在场景里有什么？" |
| **最佳实践** | 提供工作流建议 | "如何优化这个场景？" |
| **错误诊断** | 解释 UBM 返回的错误 | "为什么创建失败了？" |
| **一键操作** | 封装常用 UBM 调用 | "快速创建一个工作室场景" |

### 3.2 架构设计

```
LBD/
├── skill.yml                  # OpenClaw Skill 配置
├── pyproject.toml
│
├── src/
│   ├── __init__.py
│   ├── skill.py              # Skill 主类
│   │
│   ├── ubm_client/           # UBM 客户端封装
│   │   ├── __init__.py
│   │   ├── client.py         # 调用 UBM CLI
│   │   ├── parser.py         # 解析 UBM 输出
│   │   └── error_handler.py  # 错误处理/翻译
│   │
│   ├── teaching/             # 教学系统
│   │   ├── __init__.py
│   │   ├── guides.py         # 使用指南
│   │   ├── examples.py       # 示例库
│   │   └── tutor.py          # 交互式教学
│   │
│   ├── config/                 # 配置管理
│   │   ├── __init__.py
│   │   ├── wizard.py         # 配置向导
│   │   ├── validator.py      # 配置验证
│   │   └── templates.py      # 配置模板
│   │
│   ├── scene_understanding/    # 场景理解 (差异化)
│   │   ├── __init__.py
│   │   ├── analyzer.py       # 场景分析
│   │   ├── semantic.py       # 语义标注
│   │   └── description.py    # 生成自然语言描述
│   │
│   └── tools/                  # LBD 特有 Tools
│       ├── __init__.py
│       ├── setup_tools.py    # 配置类工具
│       ├── workflow_tools.py # 工作流工具
│       └── helper_tools.py   # 辅助工具
│
├── docs/
│   ├── ubm_reference.md      # UBM 功能参考
│   ├── tutorials/            # 教程
│   └── best_practices.md     # 最佳实践
│
└── examples/                 # 示例场景
    ├── basic_workflow.py
    ├── studio_setup.py
    └── animation_pipeline.py
```

### 3.3 Skill Tools 设计

```python
# src/tools/setup_tools.py
from typing import Dict, Any

class SetupTools:
    """UBM 配置和安装工具"""
    
    def setup_ubm(self) -> Dict[str, Any]:
        """
        检查并配置 UBM 环境
        
        执行步骤：
        1. 检查 UBM 是否已安装
        2. 检查 Blender 是否可访问
        3. 安装 Blender 插件
        4. 测试连接
        5. 返回配置报告
        """
        # 实现...
        pass
    
    def check_ubm_status(self) -> Dict[str, Any]:
        """
        检查 UBM 运行状态
        
        返回：
        - ubm_installed: UBM 是否安装
        - ubm_version: 版本号
        - blender_detected: 是否找到 Blender
        - addon_enabled: 插件是否启用
        - connection_status: 连接状态
        """
        # 调用 ubm --version 和 ubm status
        pass
    
    def install_blender_addon(self, blender_path: str = None) -> str:
        """
        安装 UBM 的 Blender 插件
        
        Args:
            blender_path: 可选，指定 Blender 路径
        
        Returns:
            安装结果说明
        """
        # 调用 ubm install-addon
        pass


# src/tools/workflow_tools.py
class WorkflowTools:
    """预定义工作流工具"""
    
    def quick_studio_setup(self, style: str = "modern") -> str:
        """
        一键创建工作室场景
        
        调用 UBM 执行：
        1. 创建地面
        2. 添加三灯布光
        3. 设置相机
        4. 创建背景
        
        Args:
            style: 风格 (modern, studio, outdoor)
        """
        # 调用 UBM CLI
        commands = [
            "ubm object create --type PLANE --name Floor --scale 10,10,1",
            "ubm light add --type AREA --name Key --location 5,5,5 --energy 1000",
            "ubm light add --type AREA --name Fill --location -3,2,3 --energy 500",
            "ubm light add --type AREA --name Rim --location 0,-5,4 --energy 800",
            "ubm camera create --location 7,-7,5 --rotation 1.1,0,0.8",
        ]
        # 执行并返回结果
        pass
    
    def analyze_scene(self) -> Dict[str, Any]:
        """
        分析当前场景并生成报告
        
        1. 调用 UBM 获取场景信息
        2. 调用 UBM 截图
        3. 使用 LLM 分析场景
        4. 返回结构化分析
        """
        # 实现...
        pass


# src/scene_understanding/semantic.py
class SceneSemanticAnalyzer:
    """场景语义理解 (LBD 核心差异化)"""
    
    def describe_scene(self, image_path: str, scene_data: dict) -> str:
        """
        生成场景的自然语言描述
        
        不仅列出物体，还理解：
        - 场景类型（室内/室外/工作室）
        - 物体关系（沙发在桌子旁边）
        - 光照条件
        - 构图分析
        """
        # 结合图像和场景数据生成描述
        description = f"""
这是一个{self._infer_scene_type(scene_data)}场景。

主要元素：
{self._describe_objects(scene_data)}

空间关系：
{self._describe_relationships(scene_data)}

光照分析：
{self._describe_lighting(scene_data)}

建议：
{self._generate_suggestions(scene_data)}
"""
        return description
    
    def _infer_scene_type(self, scene_data: dict) -> str:
        """推断场景类型"""
        objects = scene_data.get('objects', [])
        has_furniture = any('furniture' in obj.get('tags', []) for obj in objects)
        has_nature = any(tag in ['tree', 'plant', 'terrain'] for obj in objects for tag in obj.get('tags', []))
        
        if has_furniture:
            return "室内家具"
        elif has_nature:
            return "室外自然"
        return "通用3D"
```

### 3.4 LBD 与 UBM 的协作示例

**场景：用户说"帮我创建一个工作室场景"**

```
用户 -> 小跃: "帮我创建一个工作室场景"

小跃 -> LBD: 调用 workflow_tools.quick_studio_setup

LBD -> UBM CLI:
  ├─ ubm object create --type PLANE --name Floor --scale 10,10,1
  ├─ ubm light add --type AREA --name Key --location 5,5,5 --energy 1000
  ├─ ubm light add --type AREA --name Fill --location -3,2,3 --energy 500
  ├─ ubm light add --type AREA --name Rim --location 0,-5,4 --energy 800
  └─ ubm camera create --location 7,-7,5 --rotation 1.1,0,0.8

UBM -> Blender: 执行 bpy 操作

UBM -> LBD: 返回每个命令的结果

LBD -> 小跃: 格式化结果 + 场景理解
  "已为您创建工作室场景：
   - 地面: 10x10 平面
   - 主光源 (Key): 位于 (5,5,5)，强度 1000
   - 补光 (Fill): 位于 (-3,2,3)，强度 500
   - 轮廓光 (Rim): 位于 (0,-5,4)，强度 800
   - 相机: 位于 (7,-7,5)，对准场景中心
   
   这是一个经典的三灯布光工作室，适合产品展示和角色渲染。"
```

**场景：用户说"现在场景里有什么？"**

```
用户 -> 小跃: "现在场景里有什么？"

小跃 -> LBD: 调用 scene_understanding.analyze_scene

LBD:
  ├─ 调用 UBM: ubm scene info
  ├─ 调用 UBM: ubm capture viewport (Rust 高性能截图)
  └─ 使用 LLM 分析场景数据 + 截图

LBD -> 小跃: 自然语言描述
  "场景中有：
   - 一个名为 'Cube' 的立方体位于中心
   - 三盏区域光组成专业布光
   - 相机已设置好，视角良好
   
   看起来这是一个刚开始搭建的工作室场景，
   建议可以添加一些背景物体或装饰。"
```

---

## 4. 版本同步策略

### 4.1 版本对应关系

| UBM 版本 | LBD 版本 | 说明 |
|----------|----------|------|
| 0.1.0 | 0.1.0 | 基础建模 + 配置向导 |
| 0.2.0 | 0.2.0 | 动画支持 + 工作流模板 |
| 1.0.0 | 1.0.0 | 完整功能 + 高级语义理解 |

### 4.2 开发同步流程

```
开发阶段（不推送 main）：

Week 1: UBM 基础框架
├── UBM: 创建 server.py, cli.py
└── LBD: 创建基础结构

Week 2: UBM 核心功能
├── UBM: 实现 create_primitive, transform
└── LBD: 创建 config wizard

Week 3: 集成测试
├── UBM: 完善错误处理
└── LBD: 实现 ubm_client

Week 4: 联合发布
├── UBM: tag v0.1.0 (release 分支)
└── LBD: tag v0.1.0 (release 分支)
    (main 分支仍为空)
```

### 4.3 兼容性保证

- LBD 每个版本明确声明兼容的 UBM 版本范围
- LBD 启动时检查 UBM 版本，不兼容则提示升级
- 使用语义化版本控制 (semver)

---

## 5. 与竞品的差异

### 5.1 与 BlenderMCP 的差异

| 特性 | BlenderMCP | UBM + LBD |
|------|-----------|-----------|
| 架构 | 单一 MCP Server | 核心服务 + 引导层 |
| 截图 | Python 慢速截图 | Rust 原生高性能 |
| 生态 | 仅 MCP | MCP + OpenClaw 双生态 |
| CLI | 无 | 完整 CLI 工具 |
| 教学 | 无 | LBD 提供完整教学 |
| 语义理解 | 无 | LBD 核心能力 |
| 国内体验 | 一般 | 优化 |

### 5.2 与 BlenderGPT 的差异

| 特性 | BlenderGPT | UBM + LBD |
|------|-----------|-----------|
| 架构 | Blender 内置插件 | 外部服务 + Skill |
| AI 支持 | 仅 OpenAI | 任意 Agent |
| 灵活性 | 低 | 高 |
| 维护状态 | 停止维护 | 活跃开发 |

---

## 6. 开发里程碑

### Phase 0: 基础设施 (Week 1)

- [ ] 初始化 UBM 仓库 (Python + Rust 结构)
- [ ] 初始化 LBD 仓库 (OpenClaw Skill 结构)
- [ ] 设置 CI/CD
- [ ] 创建版本同步脚本

### Phase 1: UBM 核心 (Week 2-3)

- [ ] FastMCP Server 框架
- [ ] Blender Connector
- [ ] 基础 Tools (primitives, transform)
- [ ] CLI 接口
- [ ] Blender 插件

### Phase 2: LBD 引导层 (Week 4-5)

- [ ] UBM 客户端封装
- [ ] 配置向导
- [ ] 基础教学系统
- [ ] OpenClaw Skill 集成

### Phase 3: 联合测试 (Week 6)

- [ ] UBM + LBD 联调
- [ ] 错误处理
- [ ] 文档完善

### Phase 4: Rust 截图 (Week 7)

- [ ] Rust 截图模块
- [ ] PyO3 绑定
- [ ] 跨平台测试

### Phase 5: 发布准备 (Week 8)

- [ ] 完整测试
- [ ] 文档检查
- [ ] 版本标记 (release 分支)
- [ ] **不推送到 main**

---

## 7. 关键文件结构

```
Link2/                              # 您的 Link2 文件夹
├── Link2Blender/
│   └── Link2Blender.skill/         # LBD 仓库
│       ├── docs/
│       │   └── architecture_v2.md   # 本文件
│       └── ...
│
├── UniversalBlenderMCP/            # UBM 仓库 (待初始化)
│   ├── Cargo.toml                  # Rust 配置
│   ├── pyproject.toml              # Python 配置
│   ├── src/
│   │   ├── server/                 # MCP Server
│   │   ├── cli/                    # CLI 工具
│   │   ├── blender/                # Blender 通信
│   │   └── rust_bridge/            # Rust 桥接
│   ├── rust/                       # Rust 源码
│   │   └── src/
│   │       └── screenshot.rs
│   └── addon/                      # Blender 插件
│
└── Link2Blender-Core/              # (可选) 共享核心
    # 如果 UBM 和 LBD 有大量共用代码
```

---

*文档版本: 2.0*  
*最后更新: 2026-06-06*  
*基于: 参考仓库深度分析*
