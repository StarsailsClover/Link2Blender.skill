"""UBM Tutor - Teaches agents how to use UBM"""
from typing import Dict, Any, List


class UBMTutor:
    """
    Tutor for teaching AI agents how to use UBM.
    
    Provides:
    - Capability guides
    - Usage examples
    - Error explanations
    - Best practices
    """
    
    CAPABILITIES_GUIDE = """
# UniversalBlenderMCP (UBM) Capabilities

UBM is the core engine that provides all Blender operations.
This skill (Link2Blender) guides you to use UBM effectively.

## What UBM Can Do

### 1. Basic Modeling
- `create_primitive`: Create basic shapes
  - Types: CUBE, SPHERE, CYLINDER, CONE, PLANE
  - Parameters: name, location [x,y,z], size
  
- `delete_object`: Remove objects
  
- `transform_object`: Move, rotate, scale
  - location: [x, y, z]
  - rotation: [x, y, z] in radians
  - scale: [x, y, z]

### 2. Scene Operations
- `get_scene_info`: Get current scene state
  - Lists all objects, materials, lights
  
- `clear_scene`: Remove all objects

### 3. Viewport Capture
- `capture_viewport`: Take screenshot
  - Uses Rust native for high performance
  - Parameters: output_path, width, height

### 4. Materials & Rendering
- Material creation and application
- Render settings configuration
- Image export

## How to Use UBM

### Method 1: Via CLI (when available)
```bash
ubm create --type CUBE --location 0 0 0 --size 2
ubm capture --output scene.png
```

### Method 2: Via Python Client
```python
from link2blender.ubm_client import UBMClient

client = UBMClient()
client.create_primitive("CUBE", location=[0, 0, 0])
```

## Best Practices

1. Always check UBM status first
2. Use meaningful object names
3. Capture viewport to verify results
4. Start with primitives, then modify

## Common Workflows

### Create a Simple Scene
1. Create floor (PLANE, large scale)
2. Add objects (CUBE, SPHERE, etc.)
3. Position objects
4. Capture viewport to verify

### Studio Setup
1. Create floor plane
2. Add 3-point lighting
3. Position camera
4. Set up materials
5. Render

## Error Handling

If UBM returns an error:
1. Check if UBM is installed
2. Verify Blender is running
3. Check object names exist
4. Use this skill's error explanation

## Version Compatibility

- This skill (LBD) 0.1.x requires UBM 0.1.x
- Check `compatible_ubm_versions` in skill.yml
"""
    
    def get_capabilities_guide(self) -> str:
        """Get complete capabilities guide"""
        return self.CAPABILITIES_GUIDE
    
    def get_quickstart(self) -> str:
        """Get quick start guide"""
        return """
# Quick Start with UBM

## Step 1: Setup
Ask the user to run setup if not done:
"Let me check if UBM is configured properly..."

## Step 2: Check Status
```python
from src.ubm_client import UBMClient
client = UBMClient()
status = client.get_status()
```

## Step 3: Create First Object
```python
result = client.create_primitive(
    type="CUBE",
    name="MyFirstCube",
    location=[0, 0, 0],
    size=2.0
)
```

## Step 4: Verify
```python
screenshot = client.capture_viewport()
```

## Step 5: Explain
"I've created a 2x2x2 cube at the origin. 
The screenshot shows the current viewport."
"""
    
    def get_workflow_guide(self, workflow: str) -> str:
        """Get specific workflow guide"""
        workflows = {
            "studio_setup": """
# Studio Setup Workflow

A complete 3-point lighting studio setup:

## Steps:
1. Create floor: PLANE at (0,0,0), scale (10,10,1)
2. Add key light: AREA at (5,5,5), energy 1000
3. Add fill light: AREA at (-3,2,3), energy 500  
4. Add rim light: AREA at (0,-5,4), energy 800
5. Position camera: at (7,-7,5), looking at origin
6. Capture viewport to verify

## Result:
Professional studio lighting ready for product shots.
""",
            "product_visualization": """
# Product Visualization Workflow

For showcasing products:

## Steps:
1. Import or create product model
2. Apply studio setup workflow
3. Adjust materials (metallic, roughness)
4. Set HDRI environment
5. Position camera for best angle
6. Render with high quality settings

## Tips:
- Use shallow depth of field
- Add subtle reflections
- Keep background clean
""",
            "animation_preview": """
# Animation Preview Workflow

Set up for animation preview:

## Steps:
1. Create scene with objects
2. Set up simple lighting
3. Configure camera movement
4. Set frame range
5. Preview render settings
6. Capture viewport at key frames

## Output:
Quick preview of animation timing and composition.
"""
        }
        return workflows.get(workflow, f"Workflow '{workflow}' not found. Available: {list(workflows.keys())}")
    
    def explain_error(self, error: str, context: Dict = None) -> str:
        """Explain UBM error and suggest fix"""
        error_patterns = {
            "Blender not found": {
                "cause": "Blender is not installed or not in PATH",
                "solution": "Install Blender from blender.org and ensure it's in system PATH",
                "command": "# Or specify path in UBM config"
            },
            "UBM not installed": {
                "cause": "universal-blender-mcp package not installed",
                "solution": "Install UBM using pip",
                "command": "pip install universal-blender-mcp"
            },
            "Connection refused": {
                "cause": "UBM server is not running or Blender addon not enabled",
                "solution": "Start UBM server or enable addon in Blender",
                "steps": [
                    "1. Run 'ubm serve' to start server",
                    "2. In Blender, enable UBM addon",
                    "3. Check connection in Blender sidebar"
                ]
            },
            "Object not found": {
                "cause": "Referenced object doesn't exist in scene",
                "solution": "Check object name or create object first",
                "command": "# Get list of objects:\nubm scene info"
            },
            "Execution timeout": {
                "cause": "Blender operation took too long",
                "solution": "Simplify operation or check Blender responsiveness",
                "tip": "Try with simpler geometry first"
            }
        }
        
        # Find matching error
        for pattern, info in error_patterns.items():
            if pattern.lower() in error.lower():
                return f"""
**Error Analysis:**

**Cause:** {info['cause']}

**Solution:** {info['solution']}

**Action:**
{info.get('command', '\\n'.join(info.get('steps', [])))}

**Tip:** {info.get('tip', 'Check UBM status with: ubm status')}
"""
        
        # Generic error
        return f"""
**Error:** {error}

This error is not in the common patterns. Suggestions:
1. Check UBM is installed: `pip show universal-blender-mcp`
2. Check UBM status: `ubm status`
3. Restart UBM server: `ubm serve`
4. Check Blender is running with UBM addon enabled

If the error persists, check the UBM documentation.
"""
    
    def suggest_workflow(self, user_intent: str) -> str:
        """Suggest appropriate workflow based on user intent"""
        intent_map = {
            "studio": "studio_setup",
            "product": "product_visualization",
            "render": "product_visualization",
            "animation": "animation_preview",
            "preview": "animation_preview"
        }
        
        for keyword, workflow in intent_map.items():
            if keyword in user_intent.lower():
                return f"I suggest using the '{workflow}' workflow. Let me guide you through it:"
        
        return "I can help you with several workflows: studio_setup, product_visualization, animation_preview. Which would you like to try?"
