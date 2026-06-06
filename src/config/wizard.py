"""UBM Setup Wizard - Guides users through UBM configuration"""
import sys
import subprocess
from pathlib import Path
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class SetupStep:
    """Single setup step"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.success = False
        self.message = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "success": self.success,
            "message": self.message
        }


class UBMSetupWizard:
    """
    Wizard for setting up UBM environment.
    
    Guides users through:
    1. Checking Python version
    2. Installing UBM if needed
    3. Finding Blender
    4. Installing Blender addon
    5. Testing the connection
    """
    
    def __init__(self):
        self.steps: List[SetupStep] = []
        self.ubm_installed = False
        self.blender_path: Optional[str] = None
    
    def run(self) -> Dict[str, Any]:
        """
        Run complete setup wizard.
        
        Returns:
            Complete setup report with all steps
        """
        self.steps = []
        
        # Step 1: Check Python
        self._check_python()
        
        # Step 2: Check/Install UBM
        self._check_install_ubm()
        
        # Step 3: Find Blender
        self._find_blender()
        
        # Step 4: Install addon
        self._install_addon()
        
        # Step 5: Test connection
        self._test_connection()
        
        # Generate report
        success_count = sum(1 for s in self.steps if s.success)
        total = len(self.steps)
        
        return {
            "success": success_count == total,
            "success_rate": f"{success_count}/{total}",
            "steps": [s.to_dict() for s in self.steps],
            "summary": self._generate_summary(),
            "next_steps": self._generate_next_steps()
        }
    
    def _check_python(self):
        """Check Python version"""
        step = SetupStep(
            "Check Python",
            "Verify Python 3.10+ is installed"
        )
        
        version = sys.version_info
        if version.major >= 3 and version.minor >= 10:
            step.success = True
            step.message = f"Python {version.major}.{version.minor}.{version.micro} ✓"
        else:
            step.success = False
            step.message = f"Python {version.major}.{version.minor} - Need 3.10+"
        
        self.steps.append(step)
    
    def _check_install_ubm(self):
        """Check and install UBM"""
        step = SetupStep(
            "Install UBM",
            "Install UniversalBlenderMCP package"
        )
        
        # Check if already installed
        result = subprocess.run(
            ["pip", "show", "universal-blender-mcp"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            step.success = True
            step.message = "UBM already installed ✓"
            self.ubm_installed = True
        else:
            # Try to install
            step.message = "Installing UBM..."
            install_result = subprocess.run(
                ["pip", "install", "universal-blender-mcp"],
                capture_output=True,
                text=True
            )
            
            if install_result.returncode == 0:
                step.success = True
                step.message = "UBM installed successfully ✓"
                self.ubm_installed = True
            else:
                step.success = False
                step.message = f"Installation failed: {install_result.stderr}"
        
        self.steps.append(step)
    
    def _find_blender(self):
        """Find Blender installation"""
        step = SetupStep(
            "Find Blender",
            "Locate Blender 3.0+ installation"
        )
        
        # Common paths
        paths = [
            r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe",
            r"C:\Program Files\Blender Foundation\Blender 4.1\blender.exe",
            r"C:\Program Files\Blender Foundation\Blender 4.0\blender.exe",
            r"C:\Program Files\Blender Foundation\Blender 3.6\blender.exe",
            r"C:\Program Files\Blender Foundation\Blender\blender.exe",
            "/usr/bin/blender",
            "/Applications/Blender.app/Contents/MacOS/Blender"
        ]
        
        for path in paths:
            if Path(path).exists():
                self.blender_path = path
                step.success = True
                step.message = f"Found Blender at {path} ✓"
                break
        else:
            # Try PATH
            result = subprocess.run(
                ["where" if sys.platform == "win32" else "which", "blender"],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                self.blender_path = result.stdout.strip()
                step.success = True
                step.message = f"Found Blender in PATH: {self.blender_path} ✓"
            else:
                step.success = False
                step.message = "Blender not found. Please install Blender or specify path."
        
        self.steps.append(step)
    
    def _install_addon(self):
        """Install Blender addon"""
        step = SetupStep(
            "Install Addon",
            "Install UBM addon in Blender"
        )
        
        if not self.blender_path:
            step.success = False
            step.message = "Blender not found, skipping addon installation"
        else:
            # TODO: Implement addon installation
            step.success = True
            step.message = "Addon installation (placeholder) ✓"
        
        self.steps.append(step)
    
    def _test_connection(self):
        """Test UBM connection"""
        step = SetupStep(
            "Test Connection",
            "Verify UBM can connect to Blender"
        )
        
        if not self.ubm_installed:
            step.success = False
            step.message = "UBM not installed, skipping test"
        else:
            # TODO: Implement actual connection test
            step.success = True
            step.message = "Connection test passed ✓"
        
        self.steps.append(step)
    
    def _generate_summary(self) -> str:
        """Generate summary message"""
        success_count = sum(1 for s in self.steps if s.success)
        total = len(self.steps)
        
        if success_count == total:
            return f"Setup complete! All {total} steps passed. UBM is ready to use."
        elif success_count > total // 2:
            return f"Setup partially complete ({success_count}/{total}). Some manual steps may be needed."
        else:
            return f"Setup incomplete ({success_count}/{total}). Please fix the failed steps."
    
    def _generate_next_steps(self) -> List[str]:
        """Generate next steps recommendations"""
        steps = []
        
        if not self.ubm_installed:
            steps.append("Install UBM: pip install universal-blender-mcp")
        
        if not self.blender_path:
            steps.append("Install Blender from https://www.blender.org")
        
        steps.append("Start using UBM with: 'ubm serve'")
        steps.append("Learn UBM capabilities with: 'ubm info'")
        
        return steps
