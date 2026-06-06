"""UBM Client - Wrapper for calling UBM CLI"""
import subprocess
import json
import shutil
from typing import Dict, Any, List, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class UBMClient:
    """
    Client for interacting with UBM (UniversalBlenderMCP).
    
    This client wraps the UBM CLI and provides a Python interface
    for Link2Blender.skill to use.
    """
    
    def __init__(self, ubm_path: str = "ubm"):
        self.ubm_path = ubm_path
        self._check_ubm()
    
    def _check_ubm(self) -> bool:
        """Check if UBM is installed"""
        if shutil.which(self.ubm_path) is None:
            logger.warning(f"UBM not found at {self.ubm_path}")
            return False
        return True
    
    def _run(self, *args, capture_output: bool = True) -> tuple:
        """Run UBM command"""
        cmd = [self.ubm_path] + list(args)
        logger.debug(f"Running: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=capture_output,
                text=True,
                timeout=30
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return 1, "", "Command timeout"
        except FileNotFoundError:
            return 1, "", f"UBM not found: {self.ubm_path}"
        except Exception as e:
            return 1, "", str(e)
    
    def get_version(self) -> Optional[str]:
        """Get UBM version"""
        code, stdout, stderr = self._run("--version")
        if code == 0:
            return stdout.strip()
        return None
    
    def get_status(self) -> Dict[str, Any]:
        """Get UBM and Blender status"""
        code, stdout, stderr = self._run("status")
        
        # Parse status output
        # This is a simplified version
        return {
            "ubm_installed": code == 0,
            "ubm_version": self.get_version(),
            "output": stdout,
            "error": stderr if code != 0 else None
        }
    
    def create_primitive(
        self,
        type: str,
        name: Optional[str] = None,
        location: Optional[List[float]] = None,
        size: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Create a primitive object via UBM.
        
        Args:
            type: Primitive type (CUBE, SPHERE, CYLINDER, etc.)
            name: Optional object name
            location: [x, y, z] coordinates
            size: Object size
        
        Returns:
            Creation result
        """
        args = ["create", "--type", type]
        
        if name:
            args.extend(["--name", name])
        if location:
            args.extend(["--location"] + [str(x) for x in location])
        if size:
            args.extend(["--size", str(size)])
        
        code, stdout, stderr = self._run(*args)
        
        if code == 0:
            return {
                "status": "success",
                "type": type,
                "name": name or f"{type}_001",
                "output": stdout
            }
        else:
            return {
                "status": "error",
                "error": stderr or stdout
            }
    
    def capture_viewport(
        self,
        output_path: Optional[str] = None,
        width: int = 1920,
        height: int = 1080
    ) -> Optional[str]:
        """
        Capture Blender viewport via UBM.
        
        Args:
            output_path: Where to save screenshot
            width: Screenshot width
            height: Screenshot height
        
        Returns:
            Path to saved screenshot, or None on error
        """
        args = ["capture", "--width", str(width), "--height", str(height)]
        
        if output_path:
            args.extend(["--output", output_path])
        
        code, stdout, stderr = self._run(*args)
        
        if code == 0:
            return stdout.strip()
        else:
            logger.error(f"Screenshot failed: {stderr}")
            return None
    
    def get_server_info(self) -> Dict[str, Any]:
        """Get UBM server info"""
        code, stdout, stderr = self._run("info")
        
        # Try to parse JSON output
        try:
            return json.loads(stdout)
        except json.JSONDecodeError:
            return {
                "status": "error" if code != 0 else "success",
                "output": stdout,
                "error": stderr
            }
