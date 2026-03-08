"""
Reflection and Critique Engine
"""

from typing import Union, List
from models.schemas import (
    IssueDraft, PRDraft, ReflectionResult, ChangeSummary
)
from tools.llm import get_llm
import json

class CriticAgent:
    """Agent that critiques and validates work"""
    
    def __init__(self):
        self.llm = get_llm()
        self.name = "Critic"
    
    def critique_issue_draft(self, issue: IssueDraft) -> ReflectionResult:
        """
        Critique an issue draft
        
        Args:
            issue: IssueDraft to critique
            
        Returns:
            ReflectionResult with critique
        """
        prompt = f"""You are a code quality critic. Critique this GitHub issue draft.

ISSUE TITLE: {issue.title}

PROBLEM DESCRIPTION:
{issue.problem_description}

EVIDENCE:
{issue.evidence}

ACCEPTANCE CRITERIA:
{chr(10).join(f'- {c}' for c in issue.acceptance_criteria)}

RISK LEVEL: {issue.risk_level.value}

Evaluate:
1. Is the problem clearly described?
2. Is evidence sufficient?
3. Are acceptance criteria specific and measurable?
4. Are there missing details?
5. Is risk assessment appropriate?

Respond in JSON:
{{
  "has_issues": boolean,
  "issues": ["issue1", "issue2"],
  "suggestions": ["suggestion1", "suggestion2"],
  "verdict": "PASS or FAIL"
}}

Output ONLY valid JSON.
"""
        
        response_text = self.llm.generate(prompt)
        data = json.loads(response_text)
        
        return ReflectionResult(
            verdict=data.get("verdict", "PASS"),
            issues=data.get("issues", []),
            suggestions=data.get("suggestions", []),
            confidence=0.95 if data.get("has_issues") == False else 0.7
        )
    
    def critique_pr_draft(self, pr: PRDraft) -> ReflectionResult:
        """
        Critique a PR draft
        
        Args:
            pr: PRDraft to critique
            
        Returns:
            ReflectionResult with critique
        """
        prompt = f"""You are a code quality critic. Critique this GitHub PR draft.

PR TITLE: {pr.title}

SUMMARY:
{pr.summary}

FILES AFFECTED:
{chr(10).join(f'- {f}' for f in pr.files_affected)}

BEHAVIOR CHANGE:
{pr.behavior_change}

TEST PLAN:
{pr.test_plan}

RISK LEVEL: {pr.risk_level.value}

Evaluate:
1. Is the change well-summarized?
2. Are all affected files listed?
3. Is behavior change clearly explained?
4. Is test plan comprehensive?
5. Is risk assessment appropriate?

Respond in JSON:
{{
  "has_issues": boolean,
  "issues": ["issue1", "issue2"],
  "suggestions": ["suggestion1", "suggestion2"],
  "verdict": "PASS or FAIL"
}}

Output ONLY valid JSON.
"""
        
        response_text = self.llm.generate(prompt)
        data = json.loads(response_text)
        
        return ReflectionResult(
            verdict=data.get("verdict", "PASS"),
            issues=data.get("issues", []),
            suggestions=data.get("suggestions", []),
            confidence=0.95 if data.get("has_issues") == False else 0.7
        )
    
    def critique_analysis(self, summary: ChangeSummary) -> ReflectionResult:
        """
        Critique code analysis summary
        
        Args:
            summary: ChangeSummary to critique
            
        Returns:
            ReflectionResult with critique
        """
        prompt = f"""You are a code review critic. Validate this code analysis.

ANALYSIS SUMMARY:
- Category: {summary.category.value}
- Risk Level: {summary.risk_level.value}
- Action: {summary.action.value}
- Issues Found: {len(summary.issues_found)}

ISSUES:
{chr(10).join(f'- {i}' for i in summary.issues_found)}

EVIDENCE:
{summary.evidence}

RECOMMENDATIONS:
{chr(10).join(f'- {r}' for r in summary.recommendations)}

Check:
1. Are issues well-supported by evidence?
2. Is risk assessment justified?
3. Are recommendations actionable?
4. Is the suggested action appropriate?

Respond in JSON:
{{
  "verdict": "PASS or FAIL",
  "issues": ["concern1"],
  "suggestions": ["improvement1"]
}}

Output ONLY valid JSON.
"""
        
        response_text = self.llm.generate(prompt)
        data = json.loads(response_text)
        
        return ReflectionResult(
            verdict=data.get("verdict", "PASS"),
            issues=data.get("issues", []),
            suggestions=data.get("suggestions", [])
        )

def get_critic() -> CriticAgent:
    """Get Critic instance"""
    return CriticAgent()
