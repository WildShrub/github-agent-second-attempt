"""
Writer Agent - Drafts Issue or PR content
"""

from typing import Optional, Union
from models.schemas import IssueDraft, PRDraft, RiskLevel
from tools.llm import get_llm
import json

class WriterAgent:
    """Agent that drafts GitHub issues and PRs"""
    
    def __init__(self):
        self.llm = get_llm()
        self.name = "Writer"
    
    def draft_issue_from_instruction(self, instruction: str) -> IssueDraft:
        """
        Draft a GitHub issue from explicit instruction
        
        Args:
            instruction: User instruction describing the issue
            
        Returns:
            IssueDraft object
        """
        prompt = f"""You are a technical writer. Based on the instruction, draft a GitHub issue.

INSTRUCTION: {instruction}

Create a well-structured GitHub issue. Respond in JSON format:
{{
  "title": "Clear, concise issue title",
  "problem_description": "Detailed description of the problem",
  "evidence": "Reference to code, logs, or examples showing the problem",
  "acceptance_criteria": ["Criterion 1", "Criterion 2", "Criterion 3"],
  "risk_level": "low",
  "labels": ["bug", "enhancement", etc]
}}

Output ONLY valid JSON.
"""
        
        response_text = self.llm.generate(prompt)
        data = json.loads(response_text)
        
        return IssueDraft(
            title=data.get("title", "Issue"),
            problem_description=data.get("problem_description", ""),
            evidence=data.get("evidence", ""),
            acceptance_criteria=data.get("acceptance_criteria", []),
            risk_level=RiskLevel(data.get("risk_level", "low")),
            labels=data.get("labels", [])
        )
    
    def draft_pr_from_instruction(self, instruction: str) -> PRDraft:
        """
        Draft a GitHub PR from explicit instruction
        
        Args:
            instruction: User instruction describing the PR
            
        Returns:
            PRDraft object
        """
        prompt = f"""You are a technical writer. Based on the instruction, draft a GitHub Pull Request.

INSTRUCTION: {instruction}

Create a well-structured PR description. Respond in JSON format:
{{
  "title": "Clear, concise PR title",
  "summary": "Summary of changes and rationale",
  "files_affected": ["path/to/file1.py", "path/to/file2.py"],
  "behavior_change": "Describe how this changes behavior",
  "test_plan": "How to test these changes",
  "risk_level": "low",
  "labels": ["enhancement", "refactor", etc]
}}

Output ONLY valid JSON.
"""
        
        response_text = self.llm.generate(prompt)
        data = json.loads(response_text)
        
        return PRDraft(
            title=data.get("title", "PR"),
            summary=data.get("summary", ""),
            files_affected=data.get("files_affected", []),
            behavior_change=data.get("behavior_change", ""),
            test_plan=data.get("test_plan", ""),
            risk_level=RiskLevel(data.get("risk_level", "low")),
            labels=data.get("labels", [])
        )
    
    def improve_issue_draft(self, issue: IssueDraft, feedback: list) -> IssueDraft:
        """
        Improve an issue draft based on feedback
        
        Args:
            issue: Original IssueDraft
            feedback: List of improvement suggestions
            
        Returns:
            Improved IssueDraft
        """
        prompt = f"""You are a technical writer improving a GitHub issue.

ORIGINAL ISSUE:
Title: {issue.title}
Problem: {issue.problem_description}
Criteria: {', '.join(issue.acceptance_criteria)}

FEEDBACK TO ADDRESS:
{chr(10).join(f'- {f}' for f in feedback)}

Improve the issue to address the feedback. Respond in JSON format with improved fields.
Output ONLY valid JSON.
"""
        
        response_text = self.llm.generate(prompt)
        data = json.loads(response_text)
        
        return IssueDraft(
            title=data.get("title", issue.title),
            problem_description=data.get("problem_description", issue.problem_description),
            evidence=data.get("evidence", issue.evidence),
            acceptance_criteria=data.get("acceptance_criteria", issue.acceptance_criteria),
            risk_level=RiskLevel(data.get("risk_level", issue.risk_level.value)),
            labels=data.get("labels", issue.labels)
        )
    
    def improve_pr_draft(self, pr: PRDraft, feedback: list) -> PRDraft:
        """
        Improve a PR draft based on feedback
        
        Args:
            pr: Original PRDraft
            feedback: List of improvement suggestions
            
        Returns:
            Improved PRDraft
        """
        prompt = f"""You are a technical writer improving a GitHub PR.

ORIGINAL PR:
Title: {pr.title}
Summary: {pr.summary}
Files affected: {', '.join(pr.files_affected)}
Test plan: {pr.test_plan}

FEEDBACK TO ADDRESS:
{chr(10).join(f'- {f}' for f in feedback)}

Improve the PR to address the feedback. Respond in JSON format with improved fields.
Output ONLY valid JSON.
"""
        
        response_text = self.llm.generate(prompt)
        data = json.loads(response_text)
        
        return PRDraft(
            title=data.get("title", pr.title),
            summary=data.get("summary", pr.summary),
            files_affected=data.get("files_affected", pr.files_affected),
            behavior_change=data.get("behavior_change", pr.behavior_change),
            test_plan=data.get("test_plan", pr.test_plan),
            risk_level=RiskLevel(data.get("risk_level", pr.risk_level.value)),
            labels=data.get("labels", pr.labels)
        )

def get_writer() -> WriterAgent:
    """Get Writer instance"""
    return WriterAgent()
