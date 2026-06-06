# Link2Blender Skill 架构设计方案

## 1. 核心设计原则

### 1.1 设计目标
- **零侵入式集成**：不修改 Blender 源码，通过标准插件机制扩展
- **双向实时通信**：AI Agent ↔ Blender 实时双向交互
- **多 AI 兼容**：支持 Claude、GPT、小跃等多种 AI Agent
- **标准化接口**：遵循 OpenClaw Skill 规范和 MCP 协议

### 1.2 技术选型
| 层级 | 技术选型 | 理由 |
|------|---------|------|
| 通信协议 | **OpenClaw Channel + 可选 MCP** | 原生支持，标准化接口 |
| Blender 插件 | **Python + bpy** | 官方 API，功能完整 |
| 数据交换 | **glTF 2.0 (主) + USD (次)** | 行业通用，Blender 原生支持 |
| 序列化 | **JSON-RPC / MsgPack** | 轻量高效，跨语言友好 |

---

## 2. 整体架构设计

### 2.1 三层架构

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI Agent Layer (小跃/OpenClaw)               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │  Skill API  │  │  场景理解   │  │  代码生成   │             │
│  └──────┬──────┘  └─────────────┘  └─────────────┘             │
└─────────┼───────────────────────────────────────────────────────┘
          │ OpenClaw Protocol / MCP
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Communication Layer (通信层)                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Link2Blender Skill (Python)                 │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │   │
│  │  │ 指令解析器   │  │ 场景序列化   │  │ 错误处理     │  │   │
│  │  └──────┬───────┘  └──────────────┘  └──────────────┘  │   │
│  │         │                                              │   │
│  │  ┌──────▼──────────────────────────────────────────┐  │   │
│  │  │           Blender Connector (Socket/WebSocket)   │  │   │
│  │  │  - 连接管理  │  - 心跳检测  │  - 数据压缩        │  │   │
│  │  └──────────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
          │ TCP Socket / WebSocket (可配置端口)
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Blender Layer (Blender 内部)                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │           Link2Blender Addon (addon.py)                  │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────────────┐ │   │
│  │  │  Socket    │  │  bpy API   │  │  场景信息提取      │ │   │
│  │  │  Server    │  │  Executor  │  │  (Objects/Materials│ │   │
│  │  └────────────┘  └────────────┘  └────────────────────┘ │   │
│  │                                                           │   │
│  │  ┌─────────────────────────────────────────────────────┐  │   │
│  │  │              3D 操作模块                             │  │   │
│  │  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌────────────┐ │  │   │
│  │  │  │ 建模    │ │ 材质    │ │ 灯光    │ │ 动画       │ │  │   │
│  │  │  │ Mesh    │ │ Shader  │ │ Light   │ │ Animation  │ │  │   │
│  │  │  └─────────┘ └─────────┘ └─────────┘ └────────────┘ │  │   │
│  │  └─────────────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. 功能边界与 API 设计

### 3.1 第一阶段 MVP 功能 (V0.1)

| 模块 | 支持操作 | 对应 bpy API |
|------|---------|-------------|
| **场景管理** | 获取场景信息、清空场景、导入/导出 | `bpy.data.scenes`, `bpy.ops.import_scene` |
| **基础建模** | 创建/删除基础几何体（Cube/Sphere/Cylinder等） | `bpy.ops.mesh.primitive_*` |
| **变换操作** | 移动、旋转、缩放、设置位置 | `bpy.ops.transform.*` |
| **材质基础** | 创建材质、应用颜色、基础BSDF设置 | `bpy.data.materials`, `bpy.ops.material.new` |
| **灯光相机** | 添加灯光、设置相机视角 | `bpy.ops.object.light_add`, `bpy.ops.object.camera_add` |
| **渲染** | 设置渲染引擎、渲染图片 | `bpy.ops.render.render` |

### 3.2 第二阶段扩展功能 (V0.2)

| 模块 | 支持操作 |
|------|---------|
| **高级建模** | 修改器(Modifiers)、布尔运算、细分表面 |
| **UV 展开** | 自动 UV 展开、UV 编辑 |
| **材质高级** | 节点编辑器操作、程序化纹理、PBR材质 |
| **动画** | 关键帧设置、动画播放、骨骼动画 |
| **物理** | 刚体、布料、粒子系统 |
| **外部集成** | Hyper3D Rodin、Sketchfab API、Poly Haven |

### 3.3 第三阶段高级功能 (V0.3)

| 模块 | 支持操作 |
|------|---------|
| **几何节点** | Geometry Nodes 程序化生成 |
| ** sculpting** | 雕刻模式操作 |
| **视频合成** | Video Sequence Editor |
| **Python 脚本** | 执行自定义 bpy 脚本 |

---

## 4. 数据协议设计

### 4.1 消息格式 (JSON-RPC 2.0)

```json
// 请求示例：创建立方体
{
  "jsonrpc": "2.0",
  "method": "blender.object.create_primitive",
  "params": {
    "type": "CUBE",
    "name": "MyCube",
    "location": [0, 0, 0],
    "size": 2.0
  },
  "id": 1
}

// 响应示例
{
  "jsonrpc": "2.0",
  "result": {
    "object_id": "Cube_001",
    "name": "MyCube",
    "location": [0, 0, 0],
    "vertices": 8,
    "faces": 6
  },
  "id": 1
}

// 错误响应
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32602,
    "message": "Invalid parameters",
    "data": "Unknown primitive type: 'PYRAMID'"
  },
  "id": 1
}
```

### 4.2 场景信息导出格式

```json
{
  "scene": {
    "name": "Scene",
    "objects_count": 5,
    "objects": [
      {
        "name": "Cube",
        "type": "MESH",
        "location": [0, 0, 0],
        "rotation": [0, 0, 0],
        "scale": [1, 1, 1],
        "materials": ["Material.001"],
        "vertex_count": 8,
        "face_count": 6
      },
      {
        "name": "Camera",
        "type": "CAMERA",
        "location": [7.36, -6.93, 4.96],
        "rotation": [1.11, 0, 0.81]
      }
    ],
    "materials": [
      {
        "name": "Material.001",
        "type": "Principled BSDF",
        "base_color": [0.8, 0.2, 0.2, 1.0],
        "roughness": 0.5,
        "metallic": 0.0
      }
    ],
    "lights": [...],
    "cameras": [...]
  }
}
```

---

## 5. 与 OpenClaw 集成方案

### 5.1 Skill 接口定义

```yaml
# link2blender.skill.yml
name: Link2Blender
description: Connect your AI Agent to Blender for 3D modeling, materials, and animation
version: 0.1.0
author: StarSails
type: skill

channels:
  supported:
    - xiaoyue      # 小跃桌面端
    - stepclaw     # StepClaw 运行时
    - claude       # Claude Desktop (via MCP)
    - cursor       # Cursor IDE

requirements:
  blender: ">=3.0.0"
  python: ">=3.10"

entry_points:
  skill: link2blender.skill:Skill
  addon: addon.py  # Blender 插件
  mcp_server: mcp_server.py  # 可选 MCP 兼容层

tools:
  # 场景操作
  - name: get_scene_info
    description: Get current scene information including objects, materials, lights
  
  # 建模操作
  - name: create_primitive
    description: Create basic primitives (cube, sphere, cylinder, etc.)
  
  - name: delete_object
    description: Delete object by name
  
  - name: transform_object
    description: Move, rotate, or scale object
  
  # 材质操作
  - name: create_material
    description: Create and apply material to object
  
  - name: set_material_color
    description: Set base color of material
  
  # 灯光相机
  - name: add_light
    description: Add light source to scene
  
  - name: set_camera
    description: Set active camera and viewpoint
  
  # 导入导出
  - name: import_model
    description: Import 3D model (glTF, OBJ, FBX)
  
  - name: export_model
    description: Export scene to file format
  
  - name: render_scene
    description: Render current scene to image
```

---

## 6. 开发里程碑

### 阶段一：基础架构 (Week 1-2)
- [x] 调研完成
- [ ] 设计 Blender Addon 基础框架
- [ ] 实现 Socket Server 通信层
- [ ] 设计 JSON-RPC 协议
- [ ] Skill 基础脚手架

### 阶段二：核心功能 (Week 3-4)
- [ ] 实现场景信息获取
- [ ] 实现基础建模操作
- [ ] 实现材质基础操作
- [ ] 实现变换操作
- [ ] 实现导入/导出 (glTF/OBJ)

### 阶段三：集成测试 (Week 5-6)
- [ ] OpenClaw Skill 集成
- [ ] 错误处理与日志
- [ ] 示例场景与文档
- [ ] 单元测试

### 阶段四：高级功能 (Week 7-8)
- [ ] 动画支持
- [ ] 节点材质编辑
- [ ] 外部 API 集成 (可选)
- [ ] MCP 协议兼容层

---

## 7. 文件结构规划

```
Link2Blender/
├── README.md
├── LICENSE
├── skill.yml                    # Skill 配置文件
├── pyproject.toml              # Python 项目配置
│
├── src/
│   ├── __init__.py
│   ├── skill.py                # OpenClaw Skill 主入口
│   ├── client.py               # Blender 连接客户端
│   ├── protocol.py             # JSON-RPC 协议实现
│   ├── models.py               # 数据模型定义
│   │
│   └── tools/                  # 工具函数
│       ├── __init__.py
│       ├── scene.py            # 场景操作
│       ├── modeling.py         # 建模操作
│       ├── material.py         # 材质操作
│       ├── transform.py        # 变换操作
│       ├── io_ops.py           # 导入导出
│       └── render.py           # 渲染操作
│
├── addon/                      # Blender 插件
│   ├── __init__.py
│   ├── addon.py                # 插件主文件
│   ├── server.py               # Socket Server
│   ├── handlers.py             # 请求处理器
│   ├── operators.py            # bpy 操作封装
│   └── utils.py                # 工具函数
│
├── mcp/                        # MCP 兼容层 (可选)
│   ├── __init__.py
│   └── mcp_server.py
│
├── tests/                      # 测试
│   ├── __init__.py
│   ├── test_client.py
│   └── test_protocol.py
│
├── examples/                   # 示例
│   ├── basic_modeling.py
│   ├── material_setup.py
│   └── animation_demo.py
│
└── docs/                       # 文档
    ├── architecture.md
    ├── api_reference.md
    └── tutorial.md
```

---

## 8. 技术风险与应对

| 风险 | 影响 | 应对措施 |
|------|------|---------|
| Blender API 变更 | 高 | 锁定 Blender 3.0+ LTS 版本，定期测试 |
| 跨平台兼容性 | 中 | Windows/Mac/Linux 全面测试，使用标准 Python |
| 性能瓶颈 | 中 | 数据压缩、增量更新、异步处理 |
| 复杂场景序列化 | 中 | glTF 为主，USD 为辅，限制导出精度 |
| 用户 Blender 版本差异 | 中 | 版本检测，向后兼容策略 |

---

## 9. 下一步行动

1. **确认功能范围**：请确认第一阶段 MVP 功能是否满足需求
2. **技术选型确认**：确认是否采用 Socket 通信 + JSON-RPC 方案
3. **Blender 版本**：确认目标支持的 Blender 版本范围
4. **开始开发**：按里程碑开始第一阶段开发

---

*文档版本: 0.1.0*  
*最后更新: 2026-06-06*
