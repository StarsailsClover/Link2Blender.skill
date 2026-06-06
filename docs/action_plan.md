# Link2Blender 套件开发行动计划

> **执行日期**: 2026-06-06  
> **目标版本**: v0.1.0 MVP  
> **开发周期**: 8 周  
> **团队**: 待定  

---

## 执行摘要

基于竞品分析，我们确定了 **Link2Blender 套件** 的双仓库战略：

| 仓库 | 定位 | 目标生态 | 核心差异 |
|------|------|----------|----------|
| **LBD** | OpenClaw 原生 Skill | 小跃/国内 AI | 场景语义理解、工作流模板 |
| **UBM** | MCP 标准兼容层 | Claude/Cursor/国际 AI | 符合 MCP 规范、多客户端支持 |
| **Shared Core** | 共享核心库 | 两者共用 | 代码复用 >80% |

**关键成功因素**:
1. 双仓库共线开发，版本同步
2. 开发阶段代码不推送到 main 分支
3. 聚焦差异化：场景语义理解 + 工作流复用
4. 8 周内完成 MVP

---

## Phase 0: 基础设施搭建 (Week 1)

### Week 1 目标
建立双仓库结构，配置共享核心，设置自动化同步机制。

### Day 1-2: 仓库初始化

#### LBD 仓库准备 (已完成部分)

```bash
# 检查当前 LBD 状态
cd C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\Link2Blender\Link2Blender.skill
git status
git log --oneline -5

# 确保在 develop 分支工作
git checkout -b develop
git push -u origin develop

# 创建目录结构
mkdir -p src/tools
mkdir -p examples
mkdir -p tests/{unit,integration}
```

#### UBM 仓库初始化

```bash
# 进入 UBM 目录
cd C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\UniversalBlenderMCP

# 初始化 Git (如未初始化)
git init

# 创建基础文件
echo "# UniversalBlenderMCP" > README.md
echo "MIT License" > LICENSE

# 创建目录结构
mkdir -p src/{tools,resources,prompts}
mkdir -p configs
mkdir -p examples
mkdir -p tests
mkdir -p docs

# 首次提交
git add .
git commit -m "chore: initial repository structure"

# 创建 develop 分支
git checkout -b develop
```

#### Shared Core 仓库创建

```bash
# 在 GitHub 上创建新仓库 Starsails/Link2Blender-Core
# 然后在本地:

mkdir -p C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\Link2Blender-Core
cd C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\Link2Blender-Core

git init

# 创建目录结构
mkdir -p src/{connector,protocol,serialization,wrappers}
mkdir -p addon
mkdir -p tests

# 创建基础文件
cat > pyproject.toml << 'EOF'
[project]
name = "link2blender-core"
version = "0.1.0"
description = "Shared core library for Link2Blender suite"
readme = "README.md"
license = {text = "MIT"}
requires-python = ">=3.10"
dependencies = [
    "pydantic>=2.0",
    "msgpack>=1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-asyncio",
    "pytest-cov",
    "black",
    "mypy",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
EOF

cat > README.md << 'EOF'
# Link2Blender Core

Shared core library for Link2Blender suite.

Used by:
- Link2Blender.skill (OpenClaw)
- UniversalBlenderMCP (MCP)

## Installation

```bash
pip install link2blender-core
```

## Development

```bash
pip install -e ".[dev]"
pytest
```
EOF

git add .
git commit -m "chore: initial shared core structure"
git checkout -b develop
```

### Day 3-4: Git Submodule 配置

#### LBD 添加 Submodule

```bash
cd C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\Link2Blender\Link2Blender.skill

# 添加 shared-core 作为 submodule
git submodule add https://github.com/Starsails/Link2Blender-Core.git shared-core

# 提交 submodule 配置
git add .gitmodules shared-core
git commit -m "chore: add shared-core submodule"

# 创建 pyproject.toml 引用 shared-core
cat > pyproject.toml << 'EOF'
[project]
name = "link2blender"
version = "0.1.0"
description = "OpenClaw Skill for Blender integration"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "link2blender-core @ file://./shared-core",
    # 其他依赖...
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-asyncio",
]

[tool.black]
line-length = 88

[tool.mypy]
strict = true
EOF

git add pyproject.toml
git commit -m "chore: configure project dependencies"
```

#### UBM 添加 Submodule

```bash
cd C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\UniversalBlenderMCP

# 添加 shared-core 作为 submodule
git submodule add https://github.com/Starsails/Link2Blender-Core.git shared-core

git add .gitmodules shared-core
git commit -m "chore: add shared-core submodule"

# 创建 pyproject.toml
cat > pyproject.toml << 'EOF'
[project]
name = "universal-blender-mcp"
version = "0.1.0"
description = "Universal MCP server for Blender"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "link2blender-core @ file://./shared-core",
    "fastmcp>=0.4.0",
    # 其他依赖...
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-asyncio",
]
EOF

git add pyproject.toml
git commit -m "chore: configure project dependencies"
```

### Day 5-6: 同步脚本开发

#### 创建同步脚本

```bash
# 在 Link2Blender 根目录创建脚本
mkdir -p C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\scripts
cd C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\scripts

# 创建 PowerShell 同步脚本
cat > sync-repos.ps1 << 'EOF'
#!/usr/bin/env powershell
# sync-repos.ps1 - 双仓库同步脚本

param(
    [string]$SharedCoreBranch = "develop",
    [switch]$Push = $false
)

$ErrorActionPreference = "Stop"

function Write-Header($text) {
    Write-Host "`n=== $text ===" -ForegroundColor Cyan
}

function Write-Success($text) {
    Write-Host "✓ $text" -ForegroundColor Green
}

function Write-Error($text) {
    Write-Host "✗ $text" -ForegroundColor Red
}

# 路径配置
$RootDir = "C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2"
$SharedCoreDir = "$RootDir\Link2Blender-Core"
$LBDDir = "$RootDir\Link2Blender\Link2Blender.skill"
$UBMDir = "$RootDir\UniversalBlenderMCP"

Write-Header "Link2Blender 双仓库同步工具"
Write-Host "Shared Core Branch: $SharedCoreBranch"
Write-Host "Push enabled: $Push"

# 1. 更新 Shared Core
Write-Header "Step 1: 更新 Shared Core"
Set-Location $SharedCoreDir
try {
    git fetch origin
    git checkout $SharedCoreBranch
    git pull origin $SharedCoreBranch
    
    $CommitHash = git rev-parse --short HEAD
    Write-Success "Shared Core 已更新到: $CommitHash"
} catch {
    Write-Error "Shared Core 更新失败: $_"
    exit 1
}

# 2. 同步到 LBD
Write-Header "Step 2: 同步到 LBD"
Set-Location $LBDDir
try {
    git checkout develop
    git submodule update --remote shared-core
    
    $Status = git status --porcelain shared-core
    if ($Status) {
        git add shared-core
        git commit -m "chore: sync shared-core to $CommitHash"
        Write-Success "LBD 已更新 shared-core"
        
        if ($Push) {
            git push origin develop
            Write-Success "LBD 已推送到远程"
        }
    } else {
        Write-Success "LBD 已是最新版本"
    }
} catch {
    Write-Error "LBD 同步失败: $_"
    exit 1
}

# 3. 同步到 UBM
Write-Header "Step 3: 同步到 UBM"
Set-Location $UBMDir
try {
    git checkout develop
    git submodule update --remote shared-core
    
    $Status = git status --porcelain shared-core
    if ($Status) {
        git add shared-core
        git commit -m "chore: sync shared-core to $CommitHash"
        Write-Success "UBM 已更新 shared-core"
        
        if ($Push) {
            git push origin develop
            Write-Success "UBM 已推送到远程"
        }
    } else {
        Write-Success "UBM 已是最新版本"
    }
} catch {
    Write-Error "UBM 同步失败: $_"
    exit 1
}

# 4. 验证同步
Write-Header "Step 4: 验证同步"
Set-Location $LBDDir
$LBDCommit = git -C shared-core rev-parse --short HEAD

Set-Location $UBMDir
$UBMCommit = git -C shared-core rev-parse --short HEAD

if ($LBDCommit -eq $UBMCommit -and $LBDCommit -eq $CommitHash) {
    Write-Success "验证通过: 所有仓库同步到 $CommitHash"
} else {
    Write-Error "验证失败: 版本不一致"
    Write-Host "  Shared Core: $CommitHash"
    Write-Host "  LBD: $LBDCommit"
    Write-Host "  UBM: $UBMCommit"
    exit 1
}

Write-Header "同步完成"
Write-Host "所有仓库已同步到 shared-core $CommitHash"
EOF

# 创建版本发布脚本
cat > create-release.ps1 << 'EOF'
#!/usr/bin/env powershell
# create-release.ps1 - 双仓库版本发布脚本

param(
    [Parameter(Mandatory=$true)]
    [string]$Version,
    
    [switch]$DryRun = $true  # 默认不实际推送，先测试
)

$ErrorActionPreference = "Stop"

function Write-Header($text) {
    Write-Host "`n=== $text ===" -ForegroundColor Cyan
}

$RootDir = "C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2"
$Repos = @(
    @{Name="shared-core"; Path="$RootDir\Link2Blender-Core"},
    @{Name="LBD"; Path="$RootDir\Link2Blender\Link2Blender.skill"},
    @{Name="UBM"; Path="$RootDir\UniversalBlenderMCP"}
)

Write-Header "创建版本发布: v$Version"
Write-Host "Dry Run 模式: $DryRun (使用 -DryRun:`$false 实际执行)"

foreach ($Repo in $Repos) {
    Write-Header "处理 $($Repo.Name)"
    Set-Location $Repo.Path
    
    # 检查 develop 分支
    $CurrentBranch = git rev-parse --abbrev-ref HEAD
    if ($CurrentBranch -ne "develop") {
        Write-Error "$($Repo.Name) 不在 develop 分支"
        exit 1
    }
    
    # 检查工作区干净
    $Status = git status --porcelain
    if ($Status) {
        Write-Error "$($Repo.Name) 工作区不干净"
        Write-Host $Status
        exit 1
    }
    
    # 创建 release 分支
    $BranchName = "release/v$Version"
    git checkout -b $BranchName
    Write-Host "创建分支: $BranchName"
    
    # 更新版本号 (假设使用 Python 项目)
    $PyProject = Get-Content "pyproject.toml" -Raw
    $PyProject = $PyProject -replace 'version = "[^"]+"', "version = `"$Version`""
    Set-Content "pyproject.toml" $PyProject
    Write-Host "更新版本号: $Version"
    
    # 提交版本更新
    git add pyproject.toml
    git commit -m "release: v$Version"
    
    # 创建 tag
    git tag "v$Version"
    Write-Host "创建 tag: v$Version"
    
    if (-not $DryRun) {
        # 实际推送
        git push origin $BranchName
        git push origin "v$Version"
        Write-Host "已推送到远程"
    } else {
        Write-Host "[Dry Run] 跳过推送"
    }
}

Write-Header "版本发布完成"
Write-Host "版本: v$Version"
Write-Host "分支: release/v$Version"
Write-Host "Tag: v$Version"

if ($DryRun) {
    Write-Host "`n这是 Dry Run 模式，没有实际推送。"
    Write-Host "确认无误后，使用 -DryRun:`$false 实际执行"
}
EOF

git add sync-repos.ps1 create-release.ps1
git commit -m "chore: add repository sync and release scripts"
```

### Day 7: CI/CD 配置

#### LBD CI 配置

```yaml
# C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\Link2Blender\Link2Blender.skill\.github\workflows\ci.yml
name: LBD CI

on:
  push:
    branches: [develop, release/*]
  pull_request:
    branches: [main, develop]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest]
        python-version: ['3.10', '3.11']
    
    steps:
    - uses: actions/checkout@v4
      with:
        submodules: recursive
    
    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -e ".[dev]"
    
    - name: Run tests
      run: pytest tests/ -v --cov=src --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        files: ./coverage.xml

  lint:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - uses: actions/setup-python@v5
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: pip install black mypy flake8
    
    - name: Black
      run: black --check src/ tests/
    
    - name: MyPy
      run: mypy src/
```

#### UBM CI 配置

```yaml
# C:\Users\Sails\Documents\Workspace\NormalWorkspace\Coding\HPBI\Link2\UniversalBlenderMCP\.github\workflows\ci.yml
name: UBM CI

on:
  push:
    branches: [develop, release/*]
  pull_request:
    branches: [main, develop]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest]
        python-version: ['3.10', '3.11']
    
    steps:
    - uses: actions/checkout@v4
      with:
        submodules: recursive
    
    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -e ".[dev]"
    
    - name: Run tests
      run: pytest tests/ -v

  mcp-test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
      with:
        submodules: recursive
    
    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: pip install -e ".[dev]"
    
    - name: MCP Protocol Test
      run: pytest tests/mcp/ -v
```

---

## Phase 1: 核心架构 (Week 2-3)

### Week 2: Shared Core 基础

#### Day 8-9: Socket Server 实现

```python
# shared-core/src/connector/server.py
import socket
import threading
import json
import asyncio
from typing import Callable, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class ServerConfig:
    host: str = "127.0.0.1"
    port: int = 9876
    max_clients: int = 10
    buffer_size: int = 8192

class BlenderSocketServer:
    """Blender 内部 Socket Server"""
    
    def __init__(self, config: ServerConfig = None):
        self.config = config or ServerConfig()
        self.socket: Optional[socket.socket] = None
        self.running = False
        self.handlers: Dict[str, Callable] = {}
        self.clients: list = []
    
    def register_handler(self, method: str, handler: Callable):
        """注册请求处理器"""
        self.handlers[method] = handler
    
    def start(self):
        """启动服务器"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind((self.config.host, self.config.port))
        self.socket.listen(self.config.max_clients)
        self.running = True
        
        # 在后台线程运行
        thread = threading.Thread(target=self._accept_loop)
        thread.daemon = True
        thread.start()
        
        print(f"[Link2Blender] Server started on {self.config.host}:{self.config.port}")
    
    def _accept_loop(self):
        """接受客户端连接"""
        while self.running:
            try:
                client, addr = self.socket.accept()
                self.clients.append(client)
                
                # 为每个客户端创建处理线程
                client_thread = threading.Thread(
                    target=self._handle_client,
                    args=(client, addr)
                )
                client_thread.daemon = True
                client_thread.start()
            except Exception as e:
                if self.running:
                    print(f"[Link2Blender] Accept error: {e}")
    
    def _handle_client(self, client: socket.socket, addr):
        """处理客户端请求"""
        print(f"[Link2Blender] Client connected: {addr}")
        
        while self.running:
            try:
                # 接收数据
                data = client.recv(self.config.buffer_size)
                if not data:
                    break
                
                # 解析请求
                request = json.loads(data.decode('utf-8'))
                
                # 处理请求
                response = self._process_request(request)
                
                # 发送响应
                client.send(json.dumps(response).encode('utf-8'))
                
            except Exception as e:
                print(f"[Link2Blender] Client error: {e}")
                break
        
        client.close()
        self.clients.remove(client)
        print(f"[Link2Blender] Client disconnected: {addr}")
    
    def _process_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """处理单个请求"""
        method = request.get('method')
        params = request.get('params', {})
        request_id = request.get('id')
        
        if method not in self.handlers:
            return {
                'jsonrpc': '2.0',
                'error': {
                    'code': -32601,
                    'message': f'Method not found: {method}'
                },
                'id': request_id
            }
        
        try:
            result = self.handlers[method](**params)
            return {
                'jsonrpc': '2.0',
                'result': result,
                'id': request_id
            }
        except Exception as e:
            return {
                'jsonrpc': '2.0',
                'error': {
                    'code': -32603,
                    'message': str(e)
                },
                'id': request_id
            }
    
    def stop(self):
        """停止服务器"""
        self.running = False
        for client in self.clients:
            client.close()
        if self.socket:
            self.socket.close()
        print("[Link2Blender] Server stopped")
```

#### Day 10-11: Blender 插件框架

```python
# shared-core/addon/__init__.py
bl_info = {
    "name": "Link2Blender Core",
    "author": "StarSails",
    "version": (0, 1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Link2Blender",
    "description": "Core addon for Link2Blender suite",
    "category": "System",
}

import bpy
from bpy.props import BoolProperty, IntProperty, StringProperty
from bpy.types import Panel, Operator, PropertyGroup

from .server import BlenderSocketServer
from .handlers import register_handlers

# 全局服务器实例
_server_instance = None

class Link2BlenderSettings(PropertyGroup):
    """插件设置"""
    enabled: BoolProperty(
        name="Enable Server",
        description="Start socket server",
        default=False,
        update=lambda self, ctx: toggle_server(self.enabled)
    )
    port: IntProperty(
        name="Port",
        description="Server port",
        default=9876,
        min=1024,
        max=65535
    )
    host: StringProperty(
        name="Host",
        description="Server host",
        default="127.0.0.1"
    )

class LINK2BLENDER_OT_toggle_server(Operator):
    """切换服务器状态"""
    bl_idname = "link2blender.toggle_server"
    bl_label = "Toggle Server"
    bl_options = {'REGISTER'}
    
    def execute(self, context):
        settings = context.scene.link2blender_settings
        toggle_server(not settings.enabled)
        return {'FINISHED'}

class LINK2BLENDER_PT_panel(Panel):
    """主面板"""
    bl_label = "Link2Blender"
    bl_idname = "LINK2BLENDER_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Link2Blender'
    
    def draw(self, context):
        layout = self.layout
        settings = context.scene.link2blender_settings
        
        layout.prop(settings, "enabled")
        layout.prop(settings, "host")
        layout.prop(settings, "port")
        
        # 显示状态
        if _server_instance and _server_instance.running:
            layout.label(text="Status: Running", icon='CHECKMARK')
        else:
            layout.label(text="Status: Stopped", icon='X')

def toggle_server(enabled: bool):
    """启动/停止服务器"""
    global _server_instance
    
    if enabled:
        if _server_instance is None:
            from ..src.connector.server import BlenderSocketServer, ServerConfig
            
            settings = bpy.context.scene.link2blender_settings
            config = ServerConfig(
                host=settings.host,
                port=settings.port
            )
            
            _server_instance = BlenderSocketServer(config)
            register_handlers(_server_instance)
            _server_instance.start()
    else:
        if _server_instance:
            _server_instance.stop()
            _server_instance = None

def register():
    bpy.utils.register_class(Link2BlenderSettings)
    bpy.utils.register_class(LINK2BLENDER_OT_toggle_server)
    bpy.utils.register_class(LINK2BLENDER_PT_panel)
    
    bpy.types.Scene.link2blender_settings = bpy.props.PointerProperty(type=Link2BlenderSettings)

def unregister():
    # 停止服务器
    toggle_server(False)
    
    del bpy.types.Scene.link2blender_settings
    
    bpy.utils.unregister_class(LINK2BLENDER_PT_panel)
    bpy.utils.unregister_class(LINK2BLENDER_OT_toggle_server)
    bpy.utils.unregister_class(Link2BlenderSettings)

if __name__ == "__main__":
    register()
```

#### Day 12-14: Scene Serialization

```python
# shared-core/src/serialization/scene.py
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import json

class ObjectType(Enum):
    MESH = "MESH"
    CAMERA = "CAMERA"
    LIGHT = "LIGHT"
    EMPTY = "EMPTY"
    ARMATURE = "ARMATURE"

@dataclass
class Transform:
    location: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    rotation: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    scale: List[float] = field(default_factory=lambda: [1.0, 1.0, 1.0])
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "location": self.location,
            "rotation": self.rotation,
            "scale": self.scale
        }

@dataclass
class ObjectInfo:
    name: str
    type: ObjectType
    transform: Transform
    visible: bool = True
    selected: bool = False
    custom_properties: Dict[str, Any] = field(default_factory=dict)
    
    # 语义标签 (LBD 特有)
    semantic_tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "type": self.type.value,
            "transform": self.transform.to_dict(),
            "visible": self.visible,
            "selected": self.selected,
            "semantic_tags": self.semantic_tags,
            **self.custom_properties
        }

class SceneSerializer:
    """场景序列化器"""
    
    def __init__(self, use_semantic: bool = False):
        self.use_semantic = use_semantic
    
    def serialize_object(self, obj) -> ObjectInfo:
        """序列化单个对象"""
        # 基础信息
        obj_type = ObjectType(obj.type)
        transform = Transform(
            location=list(obj.location),
            rotation=list(obj.rotation_euler),
            scale=list(obj.scale)
        )
        
        info = ObjectInfo(
            name=obj.name,
            type=obj_type,
            transform=transform,
            visible=obj.visible_get(),
            selected=obj.select_get()
        )
        
        # 语义标签 (LBD 模式)
        if self.use_semantic:
            info.semantic_tags = self._infer_semantic_tags(obj)
        
        return info
    
    def _infer_semantic_tags(self, obj) -> List[str]:
        """推断对象的语义标签 (LBD 特有功能)"""
        tags = []
        
        # 基于名称推断
        name_lower = obj.name.lower()
        if any(word in name_lower for word in ["chair", "seat", " stool"]):
            tags.extend(["furniture", "seating"])
        elif any(word in name_lower for word in ["table", "desk"]):
            tags.extend(["furniture", "surface"])
        elif any(word in name_lower for word in ["lamp", "light", "bulb"]):
            tags.extend(["lighting", "illumination"])
        
        # 基于类型推断
        if obj.type == 'CAMERA':
            tags.append("viewpoint")
        elif obj.type == 'LIGHT':
            tags.append("light_source")
        
        return tags
    
    def serialize_scene(self, depsgraph=None) -> Dict[str, Any]:
        """序列化整个场景"""
        import bpy
        
        scene = bpy.context.scene
        objects = []
        
        for obj in scene.objects:
            if depsgraph:
                obj = obj.evaluated_get(depsgraph)
            objects.append(self.serialize_object(obj))
        
        return {
            "name": scene.name,
            "frame_current": scene.frame_current,
            "frame_start": scene.frame_start,
            "frame_end": scene.frame_end,
            "objects_count": len(objects),
            "objects": [obj.to_dict() for obj in objects],
            "render_engine": scene.render.engine,
            "resolution": [
                scene.render.resolution_x,
                scene.render.resolution_y
            ]
        }
```

### Week 3: 协议与客户端

#### Day 15-17: JSON-RPC 协议实现

```python
# shared-core/src/protocol/jsonrpc.py
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass
import json
import msgpack  # 二进制序列化，更高效

class JSONRPCError:
    """标准错误码"""
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603
    SERVER_ERROR = -32000

@dataclass
class JSONRPCRequest:
    method: str
    params: Dict[str, Any]
    id: Optional[str] = None
    jsonrpc: str = "2.0"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "jsonrpc": self.jsonrpc,
            "method": self.method,
            "params": self.params,
            "id": self.id
        }

@dataclass
class JSONRPCResponse:
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    id: Optional[str] = None
    jsonrpc: str = "2.0"
    
    def to_dict(self) -> Dict[str, Any]:
        data = {
            "jsonrpc": self.jsonrpc,
            "id": self.id
        }
        if self.error:
            data["error"] = self.error
        else:
            data["result"] = self.result
        return data

class JSONRPCProtocol:
    """JSON-RPC 2.0 协议处理器"""
    
    def __init__(self, use_msgpack: bool = False):
        self.use_msgpack = use_msgpack
        self.handlers: Dict[str, Callable] = {}
    
    def register(self, method: str, handler: Callable):
        """注册方法处理器"""
        self.handlers[method] = handler
    
    def parse(self, data: bytes) -> Optional[JSONRPCRequest]:
        """解析请求"""
        try:
            if self.use_msgpack:
                parsed = msgpack.unpackb(data, raw=False)
            else:
                parsed = json.loads(data.decode('utf-8'))
            
            return JSONRPCRequest(
                method=parsed.get('method'),
                params=parsed.get('params', {}),
                id=parsed.get('id'),
                jsonrpc=parsed.get('jsonrpc', '2.0')
            )
        except Exception as e:
            raise ValueError(f"Parse error: {e}")
    
    def handle(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """处理请求"""
        if request.method not in self.handlers:
            return JSONRPCResponse(
                error={
                    "code": JSONRPCError.METHOD_NOT_FOUND,
                    "message": f"Method '{request.method}' not found"
                },
                id=request.id
            )
        
        try:
            result = self.handlers[request.method](**request.params)
            return JSONRPCResponse(result=result, id=request.id)
        except TypeError as e:
            return JSONRPCResponse(
                error={
                    "code": JSONRPCError.INVALID_PARAMS,
                    "message": str(e)
                },
                id=request.id
            )
        except Exception as e:
            return JSONRPCResponse(
                error={
                    "code": JSONRPCError.INTERNAL_ERROR,
                    "message": str(e)
                },
                id=request.id
            )
    
    def serialize(self, response: JSONRPCResponse) -> bytes:
        """序列化响应"""
        if self.use_msgpack:
            return msgpack.packb(response.to_dict(), use_bin_type=True)
        else:
            return json.dumps(response.to_dict()).encode('utf-8')
```

#### Day 18-21: LBD Client + UBM Adapter

```python
# LBD: src/client.py
from shared_core.src.connector import BlenderSocketServer
from shared_core.src.protocol import JSONRPCProtocol
from shared_core.src.serialization import SceneSerializer

class Link2BlenderClient:
    """LBD 专属客户端"""
    
    def __init__(self, host: str = "127.0.0.1", port: int = 9876):
        self.host = host
        self.port = port
        self.protocol = JSONRPCProtocol()
        self.serializer = SceneSerializer(use_semantic=True)
    
    async def connect(self) -> bool:
        """建立连接"""
        # 实现连接逻辑
        pass
    
    async def get_scene_info(self) -> Dict[str, Any]:
        """获取场景信息（带语义理解）"""
        return await self._call("scene.get_info", {"semantic": True})
    
    async def create_primitive(self, type: str, **kwargs) -> Dict[str, Any]:
        """创建基础几何体"""
        return await self._call("object.create_primitive", {
            "type": type,
            **kwargs
        })
    
    async def apply_workflow(self, template_name: str, params: Dict) -> Dict:
        """应用工作流模板（LBD 特有）"""
        return await self._call("workflow.apply", {
            "template": template_name,
            "params": params
        })
    
    async def _call(self, method: str, params: Dict) -> Any:
        """内部调用方法"""
        # 实现 RPC 调用
        pass
```

```python
# UBM: src/mcp_adapter.py
from fastmcp import FastMCP
from shared_core.src.connector import BlenderSocketServer
from shared_core.src.protocol import JSONRPCProtocol

mcp = FastMCP("UniversalBlenderMCP")

class MCPAdapter:
    """MCP 协议适配器"""
    
    def __init__(self, blender_host: str = "127.0.0.1", blender_port: int = 9876):
        self.blender_host = blender_host
        self.blender_port = blender_port
        self.protocol = JSONRPCProtocol()
    
    @mcp.tool()
    async def get_scene_info() -> str:
        """Get current Blender scene information"""
        # 调用 Blender
        result = await self._call_blender("scene.get_info", {})
        return json.dumps(result, indent=2)
    
    @mcp.tool()
    async def create_primitive(
        type: str,
        name: str = None,
        location: list = None
    ) -> str:
        """Create a primitive object in Blender
        
        Args:
            type: Primitive type (CUBE, SPHERE, CYLINDER, etc.)
            name: Optional object name
            location: [x, y, z] coordinates
        """
        params = {"type": type}
        if name:
            params["name"] = name
        if location:
            params["location"] = location
        
        result = await self._call_blender("object.create_primitive", params)
        return f"Created {type}: {result.get('name')}"
    
    @mcp.resource("scene://current")
    async def get_scene_resource() -> str:
        """Access current scene as a resource"""
        result = await self._call_blender("scene.get_info", {})
        return json.dumps(result, indent=2)
    
    @mcp.prompt()
    def modeling_guide() -> str:
        """Prompt template for 3D modeling tasks"""
        return """You are a 3D modeling assistant using Blender.

When the user asks you to create or modify 3D objects:
1. First check the current scene to understand what's already there
2. Use appropriate tools to create primitives or modify objects
3. Apply materials and lighting for better visualization
4. Confirm the results with the user

Available tools:
- get_scene_info: Check current scene
- create_primitive: Add basic shapes
- transform_object: Move, rotate, scale objects
- apply_material: Set colors and materials
"""
    
    async def _call_blender(self, method: str, params: Dict) -> Dict:
        """调用 Blender"""
        # 实现 RPC 调用
        pass
```

---

## Phase 2-4: 功能实现与发布

### 关键里程碑检查点

```
Week 4: 基础建模功能
├── Day 22-23: create_primitive 完整实现
├── Day 24-25: transform_object 实现
├── Day 26-27: material 基础操作
└── Day 28: 联合测试

Week 5: 场景与导入导出
├── Day 29-30: 完整 scene_info
├── Day 31-32: import/export (glTF/OBJ)
├── Day 33-34: 视觉反馈 (截图)
└── Day 35: 性能优化

Week 6: 高级功能
├── Day 36-37: 动画关键帧
├── Day 38-39: 工作流模板 (LBD)
├── Day 40-41: MCP Resources (UBM)
└── Day 42: 集成测试

Week 7: 外部集成
├── Day 43-44: 外部 API 框架
├── Day 45-46: Poly Haven 集成 (参考 BlenderMCP)
├── Day 47-48: 错误处理完善
└── Day 49-50: 文档编写

Week 8: 发布准备
├── Day 51-52: 完整测试
├── Day 53-54: 示例场景
├── Day 55-56: 最终优化
└── Day 57-60: 发布检查 (不推送到 main)
```

---

## 执行检查清单

### Phase 0 完成标准

- [ ] Shared Core 仓库创建
- [ ] LBD 添加 shared-core submodule
- [ ] UBM 添加 shared-core submodule
- [ ] sync-repos.ps1 脚本可用
- [ ] create-release.ps1 脚本可用
- [ ] CI/CD 配置完成
- [ ] 所有仓库在 develop 分支
- [ ] 初始提交完成

### Phase 1 完成标准

- [ ] Socket Server 可运行
- [ ] Blender Addon 可加载
- [ ] JSON-RPC 协议实现
- [ ] Scene Serializer 可用
- [ ] LBD Client 框架
- [ ] UBM MCP Adapter 框架
- [ ] 基础测试通过

### 发布标准

- [ ] 所有功能测试通过
- [ ] 双仓库版本号一致
- [ ] 文档完整
- [ ] 示例可运行
- [ ] 发布分支创建
- [ ] Git Tag 创建
- [ ] **代码在 develop/release 分支，未推送到 main**

---

## 附录

### A. 常用命令速查

```bash
# 日常开发流程
cd Link2Blender-Core
git checkout develop
git pull origin develop
# 修改代码...
git commit -m "feat: xxx"
git push origin develop

# 同步到其他仓库
powershell ./scripts/sync-repos.ps1 -Push

# 创建版本
cd scripts
powershell ./create-release.ps1 -Version "0.1.0" -DryRun  # 先测试
powershell ./create-release.ps1 -Version "0.1.0"          # 实际执行

# 更新 submodule
git submodule update --remote
git add shared-core
git commit -m "chore: sync shared-core"
```

### B. 分支策略图

```
shared-core:
main ─────●────────────────────●───────
          │                    │
develop ──●──●──●──●──●────────●──●──●──
              │      │             │
release ──────●      └────●───────┘
v0.1.0                  v0.2.0

LBD:
main ──────────────────────────────────── (空，暂不推送)
develop ──●──●──●──●──●────────●──●──●──
              │      │             │
release ──────●      └────●───────┘
            (sync to    (sync to
             shared)     shared)

UBM:
main ──────────────────────────────────── (空，暂不推送)
develop ──●──●──●──●──●────────●──●──●──
              │      │             │
release ──────●      └────●───────┘
            (sync)        (sync)
```

### C. 联系与协调

**每日同步:**
- 更新 shared-core
- 同步到 LBD 和 UBM
- 运行测试

**每周评审:**
- 检查版本同步状态
- 评审功能完成度
- 调整下周计划

**发布协调:**
- 使用 create-release.ps1
- 三个仓库同时标记
- 验证版本一致性

---

*行动计划版本: 0.1.0*  
*执行日期: 2026-06-06*  
*状态: 待开始*
