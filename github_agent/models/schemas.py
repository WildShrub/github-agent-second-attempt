"""
Data models and schemas for GitHub Agent
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime

class ChangeCategory(str, Enum):
    """Categories for code changes"""
    FEATURE = "feature"
    BUGFIX = "bugfix"
    REFACTOR = "refactor"
    DOCS = "docs"
    TEST = "test"
    CHORE = "chore"
    SECURITY = "security"
    PERFORMANCE = "performance"

class RiskLevel(str, Enum):
    """Risk assessment levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ReviewAction(str, Enum):
    """Actions determined by reviewer"""
    CREATE_ISSUE = "create_issue"
    CREATE_PR = "create_pr"
    NO_ACTION = "no_action"

@dataclass
class CodeChange:
    """Represents a code change or diff"""
    file_path: str
    old_content: str
    new_content: str
    lines_added: int
    lines_removed: int
    change_type: str  # added, modified, deleted

@dataclass
class ChangeSummary:
    """Summary of reviewed changes"""
    category: ChangeCategory
    risk_level: RiskLevel
    action: ReviewAction
    issues_found: List[str] = field(default_factory=list)
    evidence: str = ""
    recommendations: List[str] = field(default_factory=list)
    files_affected: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": self.category.value,
            "risk_level": self.risk_level.value,
            "action": self.action.value,
            "issues_found": self.issues_found,
            "evidence": self.evidence,
            "recommendations": self.recommendations,
            "files_affected": self.files_affected
        }

@dataclass
class IssueDraft:
    """GitHub Issue draft"""
    title: str
    problem_description: str
    evidence: str
    acceptance_criteria: List[str]
    risk_level: RiskLevel
    labels: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "body": self._format_body(),
            "labels": self.labels
        }
    
    def _format_body(self) -> str:
        criteria = "\n".join([f"- [ ] {c}" for c in self.acceptance_criteria])
        return f"""## Problem Description
{self.problem_description}

## Evidence
{self.evidence}

## Acceptance Criteria
{criteria}

## Risk Level
{self.risk_level.value}
"""

@dataclass
class PRDraft:
    """GitHub Pull Request draft"""
    title: str
    summary: str
    files_affected: List[str]
    behavior_change: str
    test_plan: str
    risk_level: RiskLevel
    labels: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "body": self._format_body(),
            "labels": self.labels
        }
    
    def _format_body(self) -> str:
        files_list = "\n".join([f"- {f}" for f in self.files_affected])
        return f"""## Summary
{self.summary}

## Files Affected
{files_list}

## Behavior Change
{self.behavior_change}

## Test Plan
{self.test_plan}

## Risk Level
{self.risk_level.value}
"""

@dataclass
class ReflectionResult:
    """Result of reflection/critique"""
    verdict: str  # "PASS" or "FAIL"
    issues: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    confidence: float = 1.0
    
    def is_approved(self) -> bool:
        return self.verdict == "PASS"

@dataclass
class ReviewResult:
    """Complete review result (Task 1)"""
    timestamp: datetime = field(default_factory=datetime.now)
    git_diff: str = ""
    changes: List[CodeChange] = field(default_factory=list)
    summary: Optional[ChangeSummary] = None
    reflection: Optional[ReflectionResult] = None

@dataclass
class DraftResult:
    """Result after drafting Issue or PR (Task 2)"""
    draft: Optional[IssueDraft | PRDraft] = None
    reflection: Optional[ReflectionResult] = None
    approved: bool = False
    created_url: Optional[str] = None

@dataclass
class ImprovementResult:
    """Result of improving Issue or PR (Task 3)"""
    original_number: int
    type: str  # "issue" or "pr"
    issues_found: List[str]
    improved_version: Optional[IssueDraft | PRDraft] = None
    reflection: Optional[ReflectionResult] = None
