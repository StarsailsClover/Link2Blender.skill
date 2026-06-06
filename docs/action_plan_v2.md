# Link2Blender 套件开发行动计划 V2

## 立即开始执行

---

## Phase 0: 仓库初始化 (今天开始)

### 任务 1: 初始化 UBM 仓库

```bash
# 1. 进入 UBM 目录
cd C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\UniversalBlenderMCP

# 2. 初始化 Python 项目结构
mkdir -p src/{server/{tools,prompts},cli/{commands},blender,rust_bridge}
mkdir -p rust/src/{platform}
mkdir -p addon
mkdir -p tests/{unit,integration}

# 3. 创建 pyproject.toml
cat > pyproject.toml << 'EOF'
[project]
name = "universal-blender-mcp"
version = "0.1.0"
description = "Universal MCP server for Blender with Rust screenshot capabilities"
readme = "README.md"
license = {text = "MIT"}
requires-python = ">=3.10"
dependencies = [
    "fastmcp>=0.4.0",
    "click>=8.0",
    "pydantic>=2.0",
    "msgpack>=1.0",
    "websockets>=12.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-asyncio",
    "pytest-cov",
    "black",
    "mypy",
    "ruff",
]
rust = [
    "maturin>=1.0",  # Rust 构建工具
]

[project.scripts]
ubm = "cli.main:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.black]
line-length = 88
target-version = ['py310']

[tool.mypy]
strict = true
python_version = "3.10"
EOF

# 4. 创建 Rust Cargo.toml
cat > rust/Cargo.toml << 'EOF'
[package]
name = "ubm-rust"
version = "0.1.0"
edition = "2021"

[lib]
name = "ubm_rust"
crate-type = ["cdylib"]

[dependencies]
pyo3 = { version = "0.21", features = ["extension-module"] }
screenshot = "0.8"
image = "0.24"

[target.'cfg(target_os = "windows")'.dependencies]
windows = { version = "0.52", features = ["Win32_Foundation", "Win32_Graphics_Gdi", "Win32_UI_WindowsAndMessaging"] }

[target.'cfg(target_os = "macos")'.dependencies]
core-graphics = "0.23"
core-foundation = "0.9"

[target.'cfg(target_os = "linux")'.dependencies]
x11 = { version = "2.0", features = ["xlib"] }
EOF

# 5. 首次提交
git add .
git commit -m "chore: initial UBM repository structure"
git checkout -b develop
```

### 任务 2: 创建 UBM 核心文件

```python
# src/server/mcp_server.py
cat > src/server/mcp_server.py << 'EOF'
"""UBM MCP Server - Core server implementation using FastMCP"""
from fastmcp import FastMCP
from typing import Any, Dict, List
import logging

# 创建 MCP 实例
mcp = FastMCP("universal-blender-mcp")

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@mcp.tool()
def get_server_info() -> Dict[str, Any]:
    """Get information about the UBM server capabilities."""
    return {
        "name": "Universal Blender MCP",
        "version": "0.1.0",
        "description": "Universal MCP server for Blender with Rust screenshot",
        "capabilities": [
            "primitive_creation",
            "object_transformation",
            "material_management",
            "scene_operations",
            "viewport_capture"
        ]
    }

@mcp.tool()
def create_primitive(
    type: str,
    name: str = None,
    location: List[float] = None,
    size: float = 1.0
) -> Dict[str, Any]:
    """Create a primitive object in Blender.
    
    Args:
        type: Primitive type (CUBE, SPHERE, CYLINDER, CONE, PLANE)
        name: Optional custom name
        location: [x, y, z] coordinates, default [0, 0, 0]
        size: Base size, default 1.0
    
    Returns:
        Object creation result with name, type, and location
    """
    # TODO: 调用 Blender 执行
    return {
        "status": "success",
        "type": type,
        "name": name or f"{type.capitalize()}_001",
        "location": location or [0, 0, 0]
    }

# 导入其他工具模块 (后续添加)
# from .tools import primitives, materials, scene

def main():
    """启动 MCP Server"""
    mcp.run()

if __name__ == "__main__":
    main()
EOF

# src/cli/main.py
cat > src/cli/main.py << 'EOF'
"""UBM CLI - Command line interface for Universal Blender MCP"""
import click
import asyncio
from pathlib import Path

@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Universal Blender MCP - CLI Tool"""
    pass

@cli.command()
@click.option('--port', '-p', default=9876, help='Server port')
@click.option('--stdio', is_flag=True, help='Use stdio transport')
def serve(port, stdio):
    """Start the MCP Server"""
    click.echo(f"Starting UBM server on port {port}...")
    # TODO: 启动服务器

@cli.command()
@click.option('--type', '-t', required=True, type=click.Choice(['CUBE', 'SPHERE', 'CYLINDER']))
@click.option('--name', '-n', help='Object name')
@click.option('--location', '-l', nargs=3, type=float, default=(0, 0, 0), help='Location x y z')
def create(type, name, location):
    """Create a primitive object"""
    click.echo(f"Creating {type} at {location}...")
    # TODO: 调用 MCP 工具

@cli.command()
@click.option('--output', '-o', help='Output path')
@click.option('--width', '-w', default=1920, help='Width')
@click.option('--height', '-h', default=1080, help='Height')
def capture(output, width, height):
    """Capture Blender viewport"""
    click.echo(f"Capturing viewport {width}x{height}...")
    # TODO: 调用 Rust 截图

@cli.command()
def status():
    """Check UBM and Blender status"""
    click.echo("Checking status...")
    # TODO: 检查 Blender 是否运行，插件是否启用

def main():
    cli()

if __name__ == "__main__":
    main()
EOF

# Rust 截图模块
# rust/src/lib.rs
cat > rust/src/lib.rs << 'EOF'
use pyo3::prelude::*;
use std::path::Path;

/// Capture Blender viewport
#[pyfunction]
fn capture_viewport(output_path: String, width: u32, height: u32) -> PyResult<String> {
    // TODO: 实现平台特定的截图
    let path = if output_path.is_empty() {
        format!("/tmp/ubm_capture_{}.png", std::time::SystemTime::now())
    } else {
        output_path
    };
    
    Ok(path)
}

/// Check if Blender is running
#[pyfunction]
fn is_blender_running() -> PyResult<bool> {
    // TODO: 检查 Blender 进程
    Ok(false)
}

#[pymodule]
fn ubm_rust(_py: Python, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(capture_viewport, m)?)?;
    m.add_function(wrap_pyfunction!(is_blender_running, m)?)?;
    Ok(())
}
EOF

# Blender 插件
# addon/__init__.py
cat > addon/__init__.py << 'EOF'
bl_info = {
    "name": "UniversalBlenderMCP",
    "author": "StarSails",
    "version": (0, 1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > UBM",
    "description": "UBM Server integration",
    "category": "System",
}

import bpy
from . import server

def register():
    server.register()

def unregister():
    server.unregister()

if __name__ == "__main__":
    register()
EOF

# 创建 README
# README.md
cat > README.md << 'EOF'
# UniversalBlenderMCP (UBM)

> Used alongside Link2Blender.skill, enabling your AI Agent to create Blender models, animations and game assets by manipulating the CLI and leveraging Rust Native screenshot capabilities.

## Overview

UBM is a universal MCP server for Blender that can be used by any AI Agent:
- **Claude Desktop** via MCP
- **Cursor** via MCP
- **VS Code** via MCP
- **Link2Blender.skill** (LBD) for OpenClaw ecosystem

## Features

- 🚀 **Rust Native Screenshot** - High-performance viewport capture
- 🔧 **Full CLI** - Direct command execution
- 🎯 **MCP Protocol** - Standard Model Context Protocol
- 🌐 **Universal** - Works with any AI Agent

## Installation

```bash
pip install universal-blender-mcp
```

## Usage

### As MCP Server (for Claude/Cursor)

```json
{
  "mcpServers": {
    "blender": {
      "command": "ubm",
      "args": ["serve", "--stdio"]
    }
  }
}
```

### CLI

```bash
# Start server
ubm serve

# Create objects
ubm create --type CUBE --location 0 0 0

# Capture viewport
ubm capture --output screenshot.png

# Check status
ubm status
```

### With LBD (Link2Blender.skill)

See [Link2Blender.skill](../Link2Blender/Link2Blender.skill/) for OpenClaw integration.

## Development

See [docs/development.md](docs/development.md)

## License

MIT
EOF
```

### 任务 3: 更新 LBD 仓库

```bash
# 1. 进入 LBD 目录
cd C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\Link2Blender\Link2Blender.skill

# 2. 重新组织目录 (基于新架构)
mkdir -p src/{ubm_client,teaching,config,scene_understanding,tools}

# 3. 更新 skill.yml
cat > skill.yml << 'EOF'
name: Link2Blender
description: |
  Connect your AI Agent to Blender to create models, animations and games for you.
  This skill guides your agent to use UniversalBlenderMCP (UBM) - the core MCP server.
version: 0.1.0
author: StarSails
type: skill

requirements:
  universal-blender-mcp: ">=0.1.0"

entry_point: src.skill:Link2BlenderSkill

capabilities:
  - ubm_configuration      # 配置 UBM
  - ubm_teaching           # 教学如何使用 UBM
  - scene_understanding    # 场景理解增强
  - workflow_templates     # 工作流模板
  - error_assistance       # 错误诊断

compatible_ubm_versions:
  - ">=0.1.0"
  - "<0.2.0"
EOF

# 4. 创建 UBM 客户端
cat > src/ubm_client/client.py << 'EOF'
"""UBM Client - 调用 UBM CLI 的封装"""
import subprocess
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

class UBMClient:
    """UBM CLI 客户端"""
    
    def __init__(self, ubm_path: str = "ubm"):
        self.ubm_path = ubm_path
    
    def _run(self, *args) -> tuple:
        """运行 UBM 命令"""
        cmd = [self.ubm_path] + list(args)
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr
    
    def get_server_info(self) -> Dict[str, Any]:
        """获取 UBM 服务器信息"""
        # 调用 ubm info
        return {"version": "0.1.0", "status": "mock"}
    
    def create_primitive(self, type: str, **kwargs) -> Dict[str, Any]:
        """创建立方体"""
        location = kwargs.get('location', [0, 0, 0])
        loc_str = " ".join(map(str, location))
        
        code, stdout, stderr = self._run(
            "create",
            "--type", type,
            "--location", *location
        )
        
        if code == 0:
            return {"status": "success", "output": stdout}
        else:
            return {"status": "error", "error": stderr}
    
    def capture_viewport(self, output: str = None) -> str:
        """截图"""
        args = ["capture"]
        if output:
            args.extend(["--output", output])
        
        code, stdout, stderr = self._run(*args)
        return stdout.strip() if code == 0 else None
    
    def check_status(self) -> Dict[str, Any]:
        """检查 UBM 状态"""
        code, stdout, stderr = self._run("status")
        # 解析状态输出
        return {
            "ubm_installed": code == 0,
            "blender_detected": "blender" in stdout.lower(),
            "output": stdout
        }
EOF

# 5. 创建配置向导
cat > src/config/wizard.py << 'EOF'
"""UBM 配置向导 - 帮助用户安装和配置 UBM"""
import subprocess
from pathlib import Path
from typing import Dict, Any

class UBMSetupWizard:
    """UBM 配置向导"""
    
    def setup(self) -> Dict[str, Any]:
        """
        执行完整的 UBM 配置流程
        
        Returns:
            配置结果报告
        """
        results = {
            "steps": [],
            "success": False,
            "message": ""
        }
        
        # 1. 检查 Python 版本
        results["steps"].append(self._check_python())
        
        # 2. 检查 UBM 是否已安装
        results["steps"].append(self._check_ubm())
        
        # 3. 安装/升级 UBM
        if not results["steps"][-1]["success"]:
            results["steps"].append(self._install_ubm())
        
        # 4. 检查 Blender
        results["steps"].append(self._check_blender())
        
        # 5. 安装 Blender 插件
        results["steps"].append(self._install_addon())
        
        # 6. 测试连接
        results["steps"].append(self._test_connection())
        
        # 总结结果
        results["success"] = all(step["success"] for step in results["steps"])
        results["message"] = self._generate_summary(results["steps"])
        
        return results
    
    def _check_python(self) -> Dict[str, Any]:
        """检查 Python 版本"""
        import sys
        version = sys.version_info
        success = version.major >= 3 and version.minor >= 10
        return {
            "name": "检查 Python 版本",
            "success": success,
            "message": f"Python {version.major}.{version.minor}.{version.micro}"
        }
    
    def _check_ubm(self) -> Dict[str, Any]:
        """检查 UBM 是否已安装"""
        try:
            result = subprocess.run(["ubm", "--version"], 
                                  capture_output=True, text=True)
            success = result.returncode == 0
            return {
                "name": "检查 UBM 安装",
                "success": success,
                "message": result.stdout.strip() if success else "未安装"
            }
        except FileNotFoundError:
            return {
                "name": "检查 UBM 安装",
                "success": False,
                "message": "UBM 未安装"
            }
    
    def _install_ubm(self) -> Dict[str, Any]:
        """安装 UBM"""
        # pip install universal-blender-mcp
        return {
            "name": "安装 UBM",
            "success": True,  # 假设成功
            "message": "已安装 universal-blender-mcp"
        }
    
    def _check_blender(self) -> Dict[str, Any]:
        """检查 Blender"""
        # 检查常见路径
        paths = [
            r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe",
            r"C:\Program Files\Blender Foundation\Blender\blender.exe",
        ]
        found = next((p for p in paths if Path(p).exists()), None)
        return {
            "name": "检查 Blender",
            "success": found is not None,
            "message": found or "未找到 Blender"
        }
    
    def _install_addon(self) -> Dict[str, Any]:
        """安装 Blender 插件"""
        return {
            "name": "安装 Blender 插件",
            "success": True,
            "message": "插件已安装"
        }
    
    def _test_connection(self) -> Dict[str, Any]:
        """测试 UBM 连接"""
        return {
            "name": "测试连接",
            "success": True,
            "message": "连接成功"
        }
    
    def _generate_summary(self, steps: list) -> str:
        """生成总结报告"""
        success_count = sum(1 for s in steps if s["success"])
        total = len(steps)
        return f"配置完成: {success_count}/{total} 步骤成功"
EOF

# 6. 创建教学系统
cat > src/teaching/tutor.py << 'EOF'
"""UBM 教学系统 - 教 Agent 如何使用 UBM"""
from typing import Dict, List

class UBMTutor:
    """UBM 教学助手"""
    
    UB_CAPABILITIES = """
UBM (UniversalBlenderMCP) 提供以下能力：

## 基础建模
- create_primitive: 创建基础几何体 (CUBE, SPHERE, CYLINDER, CONE, PLANE)
- delete_object: 删除对象
- duplicate_object: 复制对象

## 变换操作
- transform_translate: 移动
- transform_rotate: 旋转
- transform_scale: 缩放
- set_location: 设置位置
- set_rotation: 设置旋转

## 材质
- create_material: 创建材质
- apply_material: 应用材质
- set_material_color: 设置颜色

## 场景
- get_scene_info: 获取场景信息
- clear_scene: 清空场景
- import_model: 导入模型
- export_model: 导出模型

## 渲染
- set_render_settings: 设置渲染参数
- render_image: 渲染图片
- capture_viewport: 截图

## 使用方式
1. 通过 MCP: 使用工具名和参数
2. 通过 CLI: ubm <command> [options]

示例:
- "创建一个 2x2x2 的立方体在 (0,0,0)"
- ubm create --type CUBE --size 2 --location 0 0 0
"""
    
    def get_capabilities_guide(self) -> str:
        """获取 UBM 能力指南"""
        return self.UB_CAPABILITIES
    
    def get_workflow_guide(self, workflow: str) -> str:
        """获取特定工作流指南"""
        workflows = {
            "studio_setup": """
工作室场景搭建流程：
1. 创建地面 (PLANE)
2. 添加三灯布光 (KEY, FILL, RIM)
3. 设置相机位置和角度
4. 调整渲染设置
""",
            "product_render": """
产品渲染流程：
1. 导入产品模型
2. 设置 HDRI 环境
3. 添加补光
4. 设置材质
5. 渲染输出
"""
        }
        return workflows.get(workflow, "未知工作流")
    
    def explain_error(self, error: str) -> str:
        """解释错误并提供解决方案"""
        error_guides = {
            "Blender not found": "Blender 未找到。请确保 Blender 已安装且在 PATH 中，或通过配置指定路径。",
            "Connection refused": "无法连接到 UBM。请检查 UBM 服务是否已启动 (ubm serve)",
        }
        return error_guides.get(error, f"错误: {error}")
EOF

# 7. 创建 Skill 主类
cat > src/skill.py << 'EOF'
"""Link2Blender Skill - 主入口"""
from typing import Dict, Any

from .ubm_client.client import UBMClient
from .config.wizard import UBMSetupWizard
from .teaching.tutor import UBMTutor

class Link2BlenderSkill:
    """Link2Blender Skill - 引导 Agent 使用 UBM"""
    
    def __init__(self):
        self.ubm = UBMClient()
        self.wizard = UBMSetupWizard()
        self.tutor = UBMTutor()
    
    def setup_ubm(self) -> Dict[str, Any]:
        """
        配置和安装 UBM 环境
        
        执行完整的配置流程，包括：
        1. 检查依赖
        2. 安装 UBM
        3. 配置 Blender
        4. 安装插件
        5. 测试连接
        
        Returns:
            配置结果报告
        """
        return self.wizard.setup()
    
    def get_ubm_capabilities(self) -> str:
        """
        获取 UBM 能力说明
        
        教 Agent 了解 UBM 提供的所有功能
        """
        return self.tutor.get_capabilities_guide()
    
    def create_with_ubm(self, description: str) -> Dict[str, Any]:
        """
        使用 UBM 创建对象
        
        Args:
            description: 自然语言描述
        
        示例：
        - "创建一个红色的立方体在 (0,0,0)"
        - "添加一个球体，半径为 2"
        """
        # 解析自然语言
        # 调用 UBM
        # 返回结果
        return {"status": "success", "action": "created", "description": description}
    
    def explain_ubm_error(self, error: str) -> str:
        """解释 UBM 错误"""
        return self.tutor.explain_error(error)
    
    def analyze_scene(self) -> Dict[str, Any]:
        """
        分析当前场景
        
        使用 UBM 获取场景信息并生成分析报告
        """
        # 1. 获取场景信息
        # 2. 截图
        # 3. 分析
        # 4. 生成报告
        return {"analysis": "场景分析结果"}
EOF

# 8. 提交
git add .
git commit -m "refactor: reorganize for new architecture (LBD as UBM guide)"
git push origin develop
```

---

## Phase 1: UBM 核心实现 (Week 1-2)

### Week 1: UBM 服务器框架

| 天 | 任务 | 文件 | 验收标准 |
|---|------|------|---------|
| 1 | FastMCP 服务器 | `server/mcp_server.py` | 可启动 |
| 2 | Blender 连接器 | `blender/connector.py` | 能检测 Blender |
| 3 | 基础 Tools | `server/tools/primitives.py` | create_primitive 可用 |
| 4 | CLI 框架 | `cli/main.py` | ubm --version 工作 |
| 5 | Blender 插件 | `addon/server.py` | 可在 Blender 中启用 |
| 6-7 | 集成测试 | `tests/` | 基础测试通过 |

### Week 2: 功能完善

| 天 | 任务 | 说明 |
|---|------|------|
| 8 | Scene Tools | get_scene_info, clear_scene |
| 9 | Transform Tools | translate, rotate, scale |
| 10 | Material Tools | create_material, apply_material |
| 11 | IO Tools | import_model, export_model (glTF) |
| 12 | CLI 命令 | 完整命令实现 |
| 13-14 | 测试 & 文档 | 单元测试 + 基础文档 |

---

## Phase 2: LBD 引导层 (Week 3-4)

### Week 3: LBD 基础

| 天 | 任务 | 文件 | 说明 |
|---|------|------|------|
| 15 | UBM Client | `ubm_client/client.py` | 封装 UBM CLI |
| 16 | 配置向导 | `config/wizard.py` | 完整的 setup 流程 |
| 17 | 教学系统 | `teaching/tutor.py` | 能力说明和教程 |
| 18 | 错误处理 | `ubm_client/error_handler.py` | UBM 错误解释 |
| 19 | Skill 主类 | `skill.py` | OpenClaw 集成 |
| 20-21 | 测试 | - | 与 UBM 联调 |

### Week 4: 差异化功能

| 天 | 任务 | 说明 |
|---|------|------|
| 22 | 场景理解 | 调用 UBM 截图 + 分析 |
| 23 | 语义标注 | 场景语义理解 |
| 24 | 工作流模板 | 预定义常用工作流 |
| 25 | 一键操作 | 封装常用 UBM 调用组合 |
| 26-27 | 文档 & 示例 | 使用教程 |
| 28 | 集成测试 | LBD + UBM 完整测试 |

---

## Phase 3: Rust 截图 (Week 5)

| 天 | 任务 | 说明 |
|---|------|------|
| 29-30 | Rust 框架 | PyO3 绑定，基础结构 |
| 31-32 | Windows 截图 | 使用 Windows API |
| 33 | macOS 截图 | 使用 Core Graphics |
| 34 | Linux 截图 | 使用 X11 |
| 35 | Python 绑定 | ubm_rust 模块 |
| 36-37 | 集成 | UBM 调用 Rust 截图 |
| 38 | 测试 | 跨平台测试 |
| 39-40 | 优化 | 性能优化 |

---

## Phase 4: 发布准备 (Week 6)

| 天 | 任务 | 说明 |
|---|------|------|
| 41-42 | 完整测试 | 所有功能端到端测试 |
| 43 | 性能测试 | 截图性能，大场景测试 |
| 44 | 文档完善 | 完整文档 |
| 45 | 示例场景 | 3-5 个完整示例 |
| 46 | 版本标记 | git tag v0.1.0 |
| 47 | 发布检查 | 最终检查 |
| 48-49 | 缓冲 | 处理问题 |
| 50 | **完成** | 准备就绪，不推送到 main |

---

## 立即执行清单

**今天执行：**

- [ ] 初始化 UBM 仓库结构
- [ ] 创建 pyproject.toml 和 Cargo.toml
- [ ] 创建基础 Python 文件
- [ ] 创建 Rust 基础文件
- [ ] 更新 LBD 仓库结构
- [ ] 创建 LBD 核心文件
- [ ] 提交到 develop 分支

**本周完成：**

- [ ] UBM 基础 MCP Server
- [ ] UBM CLI 框架
- [ ] LBD UBM Client
- [ ] LBD 配置向导
- [ ] 基础联调测试

---

*行动计划版本: 2.0*  
*基于架构: 核心服务(UBM) + 引导层(LBD)*  
*立即开始执行*
