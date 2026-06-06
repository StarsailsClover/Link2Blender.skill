"""Link2Blender Skill - Main entry point

This skill acts as a guide layer for UniversalBlenderMCP (UBM).
UBM provides the core Blender operations, this skill teaches agents how to use UBM.

Architecture:
- UBM = Core engine (UniversalBlenderMCP)
- LBD = Guide layer (this skill)
"""
from typing import Dict, Any, Optional
import logging

from .ubm_client.client import UBMClient
from .config.wizard import UBMSetupWizard
from .teaching.tutor import UBMTutor

logger = logging.getLogger(__name__)


class Link2BlenderSkill:
    """
    Link2Blender Skill - Guides AI agents to use UBM effectively.
    
    This skill does not directly manipulate Blender.
    Instead, it:
    1. Configures UBM environment
    2. Teaches agents how to use UBM
    3. Provides enhanced scene understanding
    4. Offers workflow templates
    
    UBM (UniversalBlenderMCP) is the core engine that actually
    performs all Blender operations.
    """
    
    def __init__(self):
        self.ubm = UBMClient()
        self.wizard = UBMSetupWizard()
        self.tutor = UBMTutor()
        logger.info("Link2Blender Skill initialized")
    
    # ========== Setup and Configuration ==========
    
    def setup_ubm(self) -> Dict[str, Any]:
        """
        Run complete UBM setup wizard.
        
        This will:
        1. Check Python version
        2. Install UBM if needed
        3. Find Blender installation
        4. Install Blender addon
        5. Test the connection
        
        Returns:
            Complete setup report
        """
        logger.info("Starting UBM setup wizard")
        return self.wizard.run()
    
    def check_ubm_status(self) -> Dict[str, Any]:
        """
        Check current UBM status.
        
        Returns:
            Status information about UBM installation and connectivity
        """
        return self.ubm.get_status()
    
    # ========== Teaching and Guidance ==========
    
    def get_ubm_capabilities(self) -> str:
        """
        Get comprehensive guide to UBM capabilities.
        
        Returns:
            Markdown-formatted guide explaining what UBM can do
        """
        return self.tutor.get_capabilities_guide()
    
    def get_quickstart_guide(self) -> str:
        """
        Get quick start guide for using UBM.
        
        Returns:
            Step-by-step quick start instructions
        """
        return self.tutor.get_quickstart()
    
    def get_workflow_guide(self, workflow_name: str) -> str:
        """
        Get specific workflow guide.
        
        Args:
            workflow_name: Name of workflow (studio_setup, product_visualization, etc.)
        
        Returns:
            Detailed workflow guide
        """
        return self.tutor.get_workflow_guide(workflow_name)
    
    def explain_ubm_error(self, error: str, context: Optional[Dict] = None) -> str:
        """
        Explain a UBM error and suggest fixes.
        
        Args:
            error: Error message from UBM
            context: Optional context about what was being attempted
        
        Returns:
            Human-readable explanation and solution
        """
        return self.tutor.explain_error(error, context)
    
    def suggest_workflow(self, user_intent: str) -> str:
        """
        Suggest appropriate workflow based on user intent.
        
        Args:
            user_intent: Description of what user wants to do
        
        Returns:
            Workflow suggestion
        """
        return self.tutor.suggest_workflow(user_intent)
    
    # ========== High-Level Operations (via UBM) ==========
    
    def create_simple_scene(self, description: str) -> Dict[str, Any]:
        """
        Create a simple scene based on description.
        
        This is a high-level operation that:
        1. Parses the description
        2. Determines appropriate UBM calls
        3. Executes via UBM client
        4. Returns results with explanation
        
        Args:
            description: Natural language description (e.g., "a cube on a plane")
        
        Returns:
            Operation result with explanation
        """
        logger.info(f"Creating scene: {description}")
        
        # Parse description and determine operations
        # This is a simplified version
        results = []
        
        # Example: "a cube on a plane"
        if "plane" in description.lower() or "floor" in description.lower():
            # Create floor
            result = self.ubm.create_primitive(
                type="PLANE",
                name="Floor",
                location=[0, 0, 0],
                size=10.0
            )
            results.append({"action": "create_floor", "result": result})
        
        if "cube" in description.lower():
            result = self.ubm.create_primitive(
                type="CUBE",
                name="Cube",
                location=[0, 0, 1],
                size=2.0
            )
            results.append({"action": "create_cube", "result": result})
        
        # Capture viewport to verify
        screenshot = self.ubm.capture_viewport()
        
        return {
            "status": "success" if all(r["result"].get("status") == "success" for r in results) else "partial",
            "description": description,
            "operations": results,
            "screenshot": screenshot,
            "explanation": f"Created scene based on: '{description}'. Used UBM to create primitives and captured viewport for verification."
        }
    
    def analyze_current_scene(self) -> Dict[str, Any]:
        """
        Analyze current scene and provide insights.
        
        This enhanced analysis:
        1. Gets scene info from UBM
        2. Captures viewport
        3. Provides semantic understanding
        4. Generates natural language description
        
        Returns:
            Scene analysis with insights
        """
        # Get basic scene info
        scene_info = self.ubm.get_server_info()
        
        # Capture viewport
        screenshot = self.ubm.capture_viewport()
        
        # TODO: Add semantic analysis
        
        return {
            "scene_info": scene_info,
            "screenshot": screenshot,
            "object_count": scene_info.get("objects_count", 0),
            "analysis": "Scene analysis (enhanced with semantic understanding)",
            "suggestions": [
                "Consider adding lighting for better visibility",
                "Check camera angle for optimal composition"
            ]
        }
    
    def apply_workflow(self, workflow: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Apply a predefined workflow.
        
        Args:
            workflow: Workflow name (studio_setup, product_visualization, etc.)
            params: Optional workflow parameters
        
        Returns:
            Workflow execution result
        """
        params = params or {}
        
        logger.info(f"Applying workflow: {workflow}")
        
        workflows = {
            "studio_setup": self._apply_studio_setup,
            "product_visualization": self._apply_product_visualization
        }
        
        if workflow not in workflows:
            return {
                "status": "error",
                "error": f"Unknown workflow: {workflow}",
                "available": list(workflows.keys())
            }
        
        return workflows[workflow](params)
    
    def _apply_studio_setup(self, params: Dict) -> Dict[str, Any]:
        """Apply studio setup workflow"""
        results = []
        
        # Create floor
        results.append(self.ubm.create_primitive(
            type="PLANE",
            name="Floor",
            location=[0, 0, 0],
            size=10.0
        ))
        
        # Add lights via UBM
        # TODO: Add light creation when UBM supports it
        
        # Capture result
        screenshot = self.ubm.capture_viewport()
        
        return {
            "status": "success",
            "workflow": "studio_setup",
            "results": results,
            "screenshot": screenshot,
            "explanation": "Created studio setup with floor. Use UBM directly to add lighting."
        }
    
    def _apply_product_visualization(self, params: Dict) -> Dict[str, Any]:
        """Apply product visualization workflow"""
        # Similar implementation
        return {
            "status": "success",
            "workflow": "product_visualization",
            "explanation": "Product visualization setup (placeholder)"
        }
    
    # ========== Utility ==========
    
    def get_version(self) -> str:
        """Get skill version"""
        return "0.1.0"
    
    def get_info(self) -> Dict[str, Any]:
        """Get skill information"""
        return {
            "name": "Link2Blender",
            "version": "0.1.0",
            "description": "Guide layer for UniversalBlenderMCP",
            "core_dependency": "universal-blender-mcp>=0.1.0",
            "capabilities": [
                "ubm_setup",
                "ubm_teaching",
                "scene_understanding",
                "workflow_templates",
                "error_assistance"
            ]
        }
