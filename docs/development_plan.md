# Link2Blender Skill 详细开发计划

## 项目概述
- **项目名称**: Link2Blender Skill (LBD)
- **版本**: 0.1.0 (MVP)
- **开发周期**: 8 周
- **目标平台**: Windows / macOS / Linux
- **目标 Blender 版本**: 3.0.0 - 4.x LTS

---

## 第一阶段：基础架构搭建 (Week 1-2)

### Week 1: 项目初始化与 Blender 插件框架

#### Day 1-2: 项目结构搭建
**目标**: 建立完整项目目录结构和基础配置

| 任务 | 负责人 | 交付物 | 验收标准 |
|------|--------|--------|----------|
| 创建项目目录结构 | - | 完整目录树 | 所有目录存在且命名规范 |
| 编写 `pyproject.toml` | - | 配置文件 | 包含依赖、版本、元信息 |
| 编写 `skill.yml` | - | Skill 配置 | 符合 OpenClaw 规范 |
| 初始化 Git 仓库 | - | .git/ | 包含 .gitignore 和初始提交 |

**技术细节**:
```toml
# pyproject.toml 关键配置
[project]
name = "link2blender"
version = "0.1.0"
dependencies = [
    "pydantic>=2.0",
    "msgpack>=1.0",
    "websockets>=12.0",
]

[project.optional-dependencies]
dev = ["pytest", "black", "mypy"]
```

#### Day 3-4: Blender 插件基础框架
**目标**: 创建可运行的 Blender 插件基础

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 编写 `addon/__init__.py` | 插件注册代码 | 可在 Blender 中启用 |
| 编写 `addon/addon.py` | 插件主类 | 显示在 Blender 插件列表 |
| 编写 `addon/properties.py` | 属性定义 | 首选项面板显示正常 |
| 编写 `addon/panels.py` | UI 面板 | 侧边栏显示 Link2Blender 面板 |

**代码模板**:
```python
# addon/__init__.py
bl_info = {
    "name": "Link2Blender",
    "author": "StarSails",
    "version": (0, 1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Link2Blender",
    "description": "Connect AI Agent to Blender",
    "category": "System",
}

import bpy
from . import addon

def register():
    addon.register()

def unregister():
    addon.unregister()
```

#### Day 5: Socket Server 基础
**目标**: 实现 Blender 内部的 Socket Server

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 编写 `addon/server.py` | Socket Server | 可监听指定端口 |
| 实现基础消息接收 | 消息处理器 | 能接收并打印测试消息 |
| 实现基础消息发送 | 消息发送器 | 能向客户端发送消息 |
| 编写 `addon/handlers.py` | 请求处理框架 | 支持注册处理函数 |

**关键代码**:
```python
# addon/server.py
import socket
import threading
import json

class BlenderSocketServer:
    def __init__(self, host='127.0.0.1', port=5000):
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
        self.handlers = {}
    
    def start(self):
        """在后台线程启动服务器"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind((self.host, self.port))
        self.socket.listen(5)
        self.running = True
        
        thread = threading.Thread(target=self._accept_loop)
        thread.daemon = True
        thread.start()
    
    def _accept_loop(self):
        while self.running:
            client, addr = self.socket.accept()
            # 处理连接...
```

#### Day 6-7: 通信协议设计
**目标**: 实现 JSON-RPC 2.0 协议

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 编写 `src/protocol.py` | 协议实现 | 支持 JSON-RPC 2.0 |
| 消息编码/解码 | 编解码器 | 正确处理批量请求 |
| 错误处理框架 | 错误码定义 | 返回标准错误格式 |
| 心跳机制 | 心跳协议 | 检测连接状态 |

---

### Week 2: Skill 客户端与连接管理

#### Day 8-9: Skill 客户端实现
**目标**: 实现 OpenClaw Skill 与 Blender 的连接

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 编写 `src/client.py` | BlenderClient | 能连接 Blender Socket |
| 连接管理 | 连接池 | 支持重连机制 |
| 异步通信 | AsyncClient | 非阻塞 API 调用 |

**接口设计**:
```python
# src/client.py
class BlenderClient:
    def __init__(self, host='127.0.0.1', port=5000):
        self.host = host
        self.port = port
        self.socket = None
        self.connected = False
    
    async def connect(self) -> bool:
        """建立与 Blender 的连接"""
        pass
    
    async def send_command(self, method: str, params: dict) -> dict:
        """发送命令并等待响应"""
        pass
    
    async def disconnect(self):
        """断开连接"""
        pass
```

#### Day 10-11: Skill 主类实现
**目标**: 实现 OpenClaw Skill 入口

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 编写 `src/skill.py` | Skill 类 | 继承 OpenClaw Skill |
| 工具注册 | ToolRegistry | 工具可被 OpenClaw 发现 |
| 生命周期管理 | 启动/停止 | 正确初始化与清理 |

#### Day 12-13: 错误处理与日志
**目标**: 完善的错误处理和日志系统

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 编写 `src/exceptions.py` | 异常类 | 分类明确的错误类型 |
| 日志配置 | Logger | 支持多级日志输出 |
| 错误恢复 | 重试机制 | 自动重连与恢复 |

#### Day 14: 第一阶段集成测试
**目标**: 验证基础架构可用性

| 测试项 | 测试内容 | 通过标准 |
|--------|----------|----------|
| 插件加载 | 在 Blender 中启用插件 | 无错误，面板显示 |
| Socket 连接 | Python 客户端连接 | 成功建立连接 |
| 心跳检测 | 长时间连接稳定性 | 10分钟无断开 |
| 简单通信 | 发送测试消息 | 往返通信正常 |

---

## 第二阶段：核心功能实现 (Week 3-4)

### Week 3: 场景与建模功能

#### Day 15-16: 场景信息工具
**目标**: 实现场景查询功能

| 任务 | API | 功能描述 |
|------|-----|----------|
| `get_scene_info` | bpy.data.scenes | 获取场景基本信息 |
| `list_objects` | bpy.data.objects | 列出所有对象 |
| `get_object_info` | object.name, type | 获取对象详情 |
| `get_materials` | bpy.data.materials | 列出材质 |

**JSON-RPC 方法**:
```json
{
  "method": "blender.scene.get_info",
  "params": {},
  "id": 1
}

{
  "method": "blender.object.get_info",
  "params": {"name": "Cube"},
  "id": 2
}
```

#### Day 17-18: 基础建模工具
**目标**: 实现基础几何体创建

| 任务 | API | 功能描述 |
|------|-----|----------|
| `create_primitive_cube` | bpy.ops.mesh.primitive_cube_add | 创建立方体 |
| `create_primitive_sphere` | bpy.ops.mesh.primitive_uv_sphere_add | 创建球体 |
| `create_primitive_cylinder` | bpy.ops.mesh.primitive_cylinder_add | 创建圆柱 |
| `create_primitive_cone` | bpy.ops.mesh.primitive_cone_add | 创建圆锥 |
| `create_primitive_torus` | bpy.ops.mesh.primitive_torus_add | 创建圆环 |
| `create_primitive_plane` | bpy.ops.mesh.primitive_plane_add | 创建平面 |

**参数设计**:
```python
{
  "method": "blender.object.create_primitive",
  "params": {
    "type": "CUBE",
    "name": "MyCube",
    "location": [0, 0, 0],
    "rotation": [0, 0, 0],
    "scale": [1, 1, 1],
    "size": 2.0
  }
}
```

#### Day 19: 对象操作工具
**目标**: 实现对象基础操作

| 任务 | API | 功能描述 |
|------|-----|----------|
| `delete_object` | bpy.ops.object.delete | 删除对象 |
| `select_object` | obj.select_set | 选择对象 |
| `duplicate_object` | bpy.ops.object.duplicate | 复制对象 |
| `rename_object` | obj.name = new_name | 重命名对象 |

#### Day 20-21: 变换操作工具
**目标**: 实现移动/旋转/缩放

| 任务 | API | 功能描述 |
|------|-----|----------|
| `transform_translate` | bpy.ops.transform.translate | 移动 |
| `transform_rotate` | bpy.ops.transform.rotate | 旋转 |
| `transform_scale` | bpy.ops.transform.resize | 缩放 |
| `set_location` | obj.location = [...] | 设置位置 |
| `set_rotation` | obj.rotation_euler = [...] | 设置旋转 |
| `set_scale` | obj.scale = [...] | 设置缩放 |

---

### Week 4: 材质、灯光与渲染

#### Day 22-23: 材质操作工具
**目标**: 实现材质创建与应用

| 任务 | API | 功能描述 |
|------|-----|----------|
| `create_material` | bpy.data.materials.new | 创建材质 |
| `apply_material` | obj.data.materials.append | 应用材质 |
| `set_material_color` | principled.base_color | 设置基础色 |
| `set_roughness` | principled.roughness | 设置粗糙度 |
| `set_metallic` | principled.metallic | 设置金属度 |
| `set_emission` | principled.emission | 设置自发光 |

**BSDF 参数映射**:
```python
PRINCIPLED_PARAMS = {
    "base_color": "Base Color",
    "subsurface": "Subsurface",
    "subsurface_color": "Subsurface Color",
    "metallic": "Metallic",
    "specular": "Specular",
    "roughness": "Roughness",
    "anisotropic": "Anisotropic",
    "sheen": "Sheen",
    "clearcoat": "Clearcoat",
    "ior": "IOR",
    "transmission": "Transmission",
    "emission": "Emission Strength",
    "emission_color": "Emission",
    "alpha": "Alpha"
}
```

#### Day 24: 灯光操作工具
**目标**: 实现灯光管理

| 任务 | API | 功能描述 |
|------|-----|----------|
| `add_light_point` | bpy.ops.object.light_add | 点光源 |
| `add_light_sun` | bpy.ops.object.light_add | 太阳光 |
| `add_light_spot` | bpy.ops.object.light_add | 聚光灯 |
| `add_light_area` | bpy.ops.object.light_add | 区域光 |
| `set_light_energy` | light.energy | 设置强度 |
| `set_light_color` | light.color | 设置颜色 |

#### Day 25-26: 导入导出工具
**目标**: 实现文件 I/O

| 任务 | API | 格式 |
|------|-----|------|
| `import_gltf` | bpy.ops.import_scene.gltf | .glb/.gltf |
| `export_gltf` | bpy.ops.export_scene.gltf | .glb/.gltf |
| `import_obj` | bpy.ops.import_scene.obj | .obj |
| `export_obj` | bpy.ops.export_scene.obj | .obj |
| `import_fbx` | bpy.ops.import_scene.fbx | .fbx |
| `export_fbx` | bpy.ops.export_scene.fbx | .fbx |

#### Day 27-28: 渲染功能
**目标**: 实现基础渲染

| 任务 | API | 功能描述 |
|------|-----|----------|
| `set_render_engine` | scene.render.engine | 切换引擎 |
| `set_resolution` | scene.render.resolution_x/y | 设置分辨率 |
| `render_image` | bpy.ops.render.render | 渲染图片 |
| `set_output_path` | scene.render.filepath | 设置输出路径 |

#### Day 29-30: 第二阶段集成测试

| 测试项 | 测试内容 | 通过标准 |
|--------|----------|----------|
| 场景查询 | 获取复杂场景信息 | 数据完整准确 |
| 建模流程 | 创建→变换→删除 | 全流程正常 |
| 材质流程 | 创建→应用→修改 | BSDF参数正确 |
| 导入导出 | glTF/OBJ/FBX | 文件正确读写 |
| 渲染测试 | Eevee/Cycles | 输出正确图片 |

---

## 第三阶段：集成优化 (Week 5-6)

### Week 5: OpenClaw 集成

#### Day 31-32: OpenClaw 工具封装
**目标**: 将 Blender 工具暴露给 OpenClaw

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 实现 `OpenTool` 类 | Tool 封装 | 符合 OpenClaw 规范 |
| 参数验证 | Pydantic 模型 | 类型安全检查 |
| 结果格式化 | 输出标准化 | 结构化返回 |
| 错误映射 | 错误转换 | OpenClaw 错误格式 |

#### Day 33-34: 场景上下文管理
**目标**: 实现智能场景上下文

| 任务 | 功能描述 | 技术方案 |
|------|----------|----------|
| 场景快照 | 保存场景状态 | 序列化关键对象 |
| 差异检测 | 检测场景变化 | 哈希对比 |
| 上下文注入 | 自动提供场景信息 | System prompt 增强 |

#### Day 35: 文档与示例
**目标**: 编写使用文档

| 文档 | 内容 | 格式 |
|------|------|------|
| README.md | 项目介绍、安装 | Markdown |
| INSTALL.md | 安装指南 | Markdown |
| QUICKSTART.md | 快速开始 | Markdown |
| API.md | API 参考 | Markdown |

#### Day 36-37: 示例场景
**目标**: 创建演示示例

| 示例 | 内容 | 目的 |
|------|------|------|
| `example_basic_modeling.py` | 基础建模演示 | 展示基础功能 |
| `example_material_setup.py` | 材质设置 | 展示材质系统 |
| `example_scene_export.py` | 场景导出 | 展示 I/O 功能 |

### Week 6: 测试与优化

#### Day 38-39: 单元测试
**目标**: 核心功能单元测试

| 模块 | 测试覆盖率 | 测试内容 |
|------|-----------|----------|
| protocol.py | 90%+ | JSON-RPC 编解码 |
| client.py | 80%+ | 连接、发送、接收 |
| tools/scene.py | 80%+ | 场景操作 |
| tools/modeling.py | 80%+ | 建模操作 |
| tools/material.py | 80%+ | 材质操作 |

**测试框架**:
```python
# tests/test_client.py
import pytest
from link2blender.client import BlenderClient

@pytest.mark.asyncio
async def test_client_connect():
    client = BlenderClient(port=5000)
    result = await client.connect()
    assert result is True
    await client.disconnect()
```

#### Day 40-41: 集成测试
**目标**: 端到端测试

| 测试场景 | 测试内容 | 预期结果 |
|----------|----------|----------|
| 完整建模流程 | 创建→编辑→材质→导出 | 无错误，文件正确 |
| 错误恢复 | 强制断开→重连 | 自动恢复功能 |
| 并发操作 | 多命令快速发送 | 顺序执行，无冲突 |
| 大场景测试 | 1000+ 对象场景 | 性能可接受 |

#### Day 42: 性能优化
**目标**: 优化关键路径

| 优化项 | 方案 | 目标 |
|--------|------|------|
| 序列化优化 | MsgPack 替代 JSON | 体积减少 30% |
| 批量操作 | 支持批量命令 | 减少往返次数 |
| 增量更新 | 只传输变化 | 减少数据传输 |
| 异步执行 | 非阻塞操作 | 提高响应速度 |

---

## 第四阶段：高级功能 (Week 7-8)

### Week 7: 动画与高级功能

#### Day 43-44: 动画基础支持
**目标**: 实现关键帧动画

| 任务 | API | 功能描述 |
|------|-----|----------|
| `set_keyframe_location` | obj.keyframe_insert | 位置关键帧 |
| `set_keyframe_rotation` | obj.keyframe_insert | 旋转关键帧 |
| `set_keyframe_scale` | obj.keyframe_insert | 缩放关键帧 |
| `play_animation` | bpy.ops.screen.animation_play | 播放动画 |
| `set_frame` | scene.frame_set | 跳转帧 |

#### Day 45-46: 修改器支持
**目标**: 实现常用修改器

| 任务 | 修改器类型 | 功能描述 |
|------|-----------|----------|
| `add_modifier_subsurf` | SUBSURF | 细分表面 |
| `add_modifier_boolean` | BOOLEAN | 布尔运算 |
| `add_modifier_array` | ARRAY | 阵列 |
| `add_modifier_mirror` | MIRROR | 镜像 |
| `add_modifier_bevel` | BEVEL | 倒角 |
| `apply_modifier` | - | 应用修改器 |

#### Day 47-48: 节点材质编辑
**目标**: 支持节点编辑

| 任务 | API | 功能描述 |
|------|-----|----------|
| `add_node` | nodes.new | 添加节点 |
| `connect_nodes` | links.new | 连接节点 |
| `set_node_property` | node.inputs[...].default_value | 设置属性 |
| `create_node_group` | bpy.data.node_groups.new | 创建节点组 |

#### Day 49-50: 外部 API 集成框架
**目标**: 预留扩展接口

| 任务 | 接口 | 描述 |
|------|------|------|
| `import_from_url` | HTTP/HTTPS | 从 URL 导入模型 |
| `texture_search` | API 接口 | 贴图搜索接口 |
| `model_generation` | API 接口 | 3D 生成接口预留 |

### Week 8: MCP 兼容与发布准备

#### Day 51-52: MCP 协议兼容层
**目标**: 实现 MCP Server 接口

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 编写 `mcp/server.py` | MCP Server | 符合 MCP 规范 |
| 工具转换 | Tool Adapter | 工具映射到 MCP |
| 资源暴露 | Resource Handler | 场景信息作为资源 |
| Prompt 支持 | Prompt Handler | 预设 Prompt 模板 |

#### Day 53-54: 打包与发布
**目标**: 准备发布版本

| 任务 | 交付物 | 验收标准 |
|------|--------|----------|
| 版本号更新 | pyproject.toml | 版本号 0.1.0 |
| CHANGELOG.md | 变更日志 | 记录所有变更 |
| 发布到 PyPI | Wheel 包 | pip install 可用 |
| 插件打包 | .zip 文件 | Blender 插件格式 |
| GitHub Release | Release 页面 | 包含所有资产 |

#### Day 55-56: 最终测试与文档
**目标**: 发布前最终验证

| 检查项 | 内容 | 状态 |
|--------|------|------|
| 全功能测试 | 所有 API 调用 | Pass |
| 跨平台测试 | Windows/Mac/Linux | Pass |
| Blender 版本测试 | 3.0/3.6/4.0/4.2 | Pass |
| 文档完整性 | 所有文档 | Complete |
| 示例运行 | 所有示例 | Pass |

#### Day 57-60: 缓冲期
用于处理意外问题和最终优化

---

## 开发工具与环境

### 开发环境配置

```bash
# 1. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate    # Windows

# 2. 安装开发依赖
pip install -e ".[dev]"

# 3. 安装 Blender 插件开发工具
# 配置 Blender Python 解释器路径到 IDE
```

### Blender 开发设置

```python
# 在 Blender 中启用开发功能
# Edit > Preferences > Interface > Developer Extras: ON
# Edit > Preferences > Interface > Python Tooltips: ON

# 加载开发中的插件
import sys
sys.path.insert(0, r"C:\Path\To\Link2Blender\addon")

import importlib
import addon
importlib.reload(addon)  # 热重载
addon.register()
```

### 测试环境

```bash
# 运行测试
pytest tests/ -v --cov=link2blender --cov-report=html

# 代码检查
black src/ tests/
mypy src/
flake8 src/

# 类型检查
mypy src/ --strict
```

---

## 质量门禁

### 代码质量标准

| 指标 | 目标 | 检查工具 |
|------|------|----------|
| 测试覆盖率 | >= 80% | pytest-cov |
| 代码格式 | 100% Black | black |
| 类型检查 | 无错误 | mypy |
| 文档覆盖率 | 所有公共 API | pydocstyle |
| 圈复杂度 | < 10 | radon |

### 测试策略

```
测试金字塔:
    /\
   /  \  E2E Tests (5%)
  /----\ Integration Tests (15%)
 /      \ Unit Tests (80%)
/________\
```

---

## 风险管理

### 技术风险

| 风险 | 概率 | 影响 | 应对策略 |
|------|------|------|----------|
| Blender API 变更 | 低 | 高 | 锁定 LTS 版本 |
| 性能问题 | 中 | 中 | 增量更新、压缩 |
| 跨平台差异 | 中 | 低 | CI/CD 多平台测试 |
| 内存泄漏 | 低 | 高 | 定期性能测试 |

### 项目风险

| 风险 | 概率 | 影响 | 应对策略 |
|------|------|------|----------|
| 进度延误 | 中 | 中 | 每周回顾，灵活调整 |
| 需求变更 | 中 | 中 | MVP 优先，迭代开发 |
| 文档不足 | 中 | 低 | 文档驱动开发 |

---

## 交付清单

### 代码交付

- [ ] 完整源代码
- [ ] 单元测试（覆盖率 >= 80%）
- [ ] 集成测试
- [ ] CI/CD 配置

### 文档交付

- [ ] README.md
- [ ] 架构设计文档
- [ ] API 参考文档
- [ ] 快速开始指南
- [ ] 示例代码
- [ ] CHANGELOG.md

### 发布资产

- [ ] PyPI 包
- [ ] Blender 插件 .zip
- [ ] GitHub Release
- [ ] 安装指南

---

## 附录

### 参考资源

- [Blender Python API 官方文档](https://docs.blender.org/api/current/)
- [glTF 2.0 规范](https://www.khronos.org/gltf/)
- [USD 官方文档](https://openusd.org/release/index.html)
- [OpenClaw Skill 规范](https://openclaw.stepfun.com)
- [BlenderMCP 参考实现](https://github.com/ahujamanish/blender-mcp)

### 设计文档

- [架构设计](./architecture_design.md)
- [API 设计](./api_design.md) (待创建)
- [测试计划](./test_plan.md) (待创建)

---

*文档版本: 0.1.0*  
*最后更新: 2026-06-06*  
*下次回顾: 每周五*
