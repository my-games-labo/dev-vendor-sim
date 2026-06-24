import subprocess
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any
from config import settings


class AIorgOSClient:
    def __init__(self):
        self.ai_org_os_path = Path(settings.ai_org_os_path).resolve()
        self.ai_org_os_home = Path(os.environ.get("AI_ORG_OS_HOME", Path.home() / ".ai-org-os"))

    def submit_issue(self, title: str, body: str, guild: str = "default") -> str:
        submit_script = self.ai_org_os_path / "runtime/pillars/inbox/submit-issue.sh"

        if not submit_script.exists():
            raise FileNotFoundError(f"submit-issue.sh not found at {submit_script}")

        result = subprocess.run(
            ["bash", str(submit_script), title, body, "--guild", guild],
            capture_output=True,
            text=True,
            cwd=str(self.ai_org_os_path)
        )

        if result.returncode != 0:
            raise RuntimeError(f"Failed to submit issue: {result.stderr}")

        issue_id = result.stdout.strip()
        return issue_id

    def get_realm_status(self) -> Dict[str, Any]:
        observe_script = self.ai_org_os_path / "runtime/pillars/observation/observe.py"

        if not observe_script.exists():
            return {"error": "observe.py not found", "available": False}

        result = subprocess.run(
            ["python3", str(observe_script), "--realm", "--format", "json"],
            capture_output=True,
            text=True,
            cwd=str(self.ai_org_os_path)
        )

        if result.returncode != 0:
            return {"error": result.stderr, "available": False}

        try:
            data = json.loads(result.stdout)
            return data
        except json.JSONDecodeError:
            return {"error": "Failed to parse observe output", "available": False}

    def get_minds_status(self, guild: Optional[str] = None) -> list[Dict[str, Any]]:
        minds_dir = self.ai_org_os_home / "minds"

        if not minds_dir.exists():
            return []

        minds = []
        for mind_path in minds_dir.iterdir():
            if not mind_path.is_dir():
                continue

            meta_file = mind_path / ".mind-meta.md"
            if not meta_file.exists():
                continue

            with open(meta_file, "r", encoding="utf-8") as f:
                content = f.read()

            mind_info = {
                "name": mind_path.name,
                "guild": self._extract_frontmatter(content, "guild"),
                "persona": self._extract_frontmatter(content, "persona"),
                "status": "active"
            }

            if guild and mind_info["guild"] != guild:
                continue

            minds.append(mind_info)

        return minds

    def check_pr_created(self, session_id: str) -> Optional[str]:
        """
        Check if a PR was created for this session.
        This is a placeholder - in production, you'd check git logs or GitHub API.
        """
        return None

    def _extract_frontmatter(self, content: str, key: str) -> Optional[str]:
        lines = content.split("\n")
        in_frontmatter = False

        for line in lines:
            if line.strip() == "---":
                if not in_frontmatter:
                    in_frontmatter = True
                else:
                    break
                continue

            if in_frontmatter and ":" in line:
                k, v = line.split(":", 1)
                if k.strip() == key:
                    return v.strip()

        return None
