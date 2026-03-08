"""
Reviewer Agent - Analyzes code changes
"""

from typing import Optional
from models.schemas import (
    ChangeSummary, ChangeCategory, RiskLevel, ReviewAction, ReviewResult, CodeChange
)
from tools.llm import get_llm
from tools.git_tools import GitTools
import json

class ReviewerAgent:
    """Agent that analyzes code changes and identifies issues"""
    
    def __init__(self):
        self.llm = get_llm()
        self.name = "Reviewer"
    
    def analyze_changes(
        self,
        git_diff: str,
        git_tools: GitTools,
        changes: list = None
    ) -> ChangeSummary:
        """
        Analyze code changes from git diff
        
        Args:
            git_diff: Git diff output
            git_tools: GitTools instance
            changes: List of CodeChange objects
            
        Returns:
            ChangeSummary with analysis
        """
        if not changes:
            changes = git_tools.parse_diff_to_changes(git_diff)
        
        # Create analysis prompt
        prompt = f"""You are a senior code reviewer. Analyze the following git diff carefully.

GIT DIFF:
```
{git_diff[:3000]}
```

{'CHANGED FILES SUMMARY:' if changes else ''}
{self._format_changes_summary(changes) if changes else ''}

Provide your analysis in JSON format with these fields:
- category: One of [feature, bugfix, refactor, docs, test, chore, security, performance]
- risk_level: One of [low, medium, high, critical]
- action: One of [create_issue, create_pr, no_action]
- issues_found: List of potential issues or concerns
- evidence: Specific evidence from the diff supporting your analysis
- recommendations: List of improvement suggestions
- files_affected: List of main files that changed

Output ONLY valid JSON, no other text.
"""
        
        # Get LLM analysis
        response_text = self.llm.generate(prompt)
        
        try:
            # Parse JSON response
            analysis = json.loads(response_text)
        except json.JSONDecodeError:
            # Fallback to safe defaults if parsing fails
            analysis = {
                "category": "refactor",
                "risk_level": "low",
                "action": "no_action",
                "issues_found": [],
                "evidence": response_text[:500],
                "recommendations": [],
                "files_affected": [c.file_path for c in changes] if changes else []
            }
        
        # Create ChangeSummary
        summary = ChangeSummary(
            category=ChangeCategory(analysis.get("category", "refactor")),
            risk_level=RiskLevel(analysis.get("risk_level", "low")),
            action=ReviewAction(analysis.get("action", "no_action")),
            issues_found=analysis.get("issues_found", []),
            evidence=analysis.get("evidence", ""),
            recommendations=analysis.get("recommendations", []),
            files_affected=analysis.get("files_affected", [])
        )
        
        return summary
    
    def _format_changes_summary(self, changes: list) -> str:
        """Format changes for display"""
        summary = []
        for change in changes:
            summary.append(
                f"- {change.file_path}: +{change.lines_added}/-{change.lines_removed}"
            )
        return "\n".join(summary)

def get_reviewer() -> ReviewerAgent:
    """Get Reviewer instance"""
    return ReviewerAgent()
