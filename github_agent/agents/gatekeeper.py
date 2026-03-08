"""
Gatekeeper Agent - Manages approvals and safety
"""

from typing import Union, Optional
from models.schemas import (
    IssueDraft, PRDraft, ReflectionResult, DraftResult
)
from tools.llm import get_llm
import json

class GatekeeperAgent:
    """Agent that manages approval flows and enforces safety checks"""
    
    def __init__(self):
        self.llm = get_llm()
        self.name = "Gatekeeper"
        self.approval_pending = False
    
    def request_approval(self, draft: Union[IssueDraft, PRDraft]) -> bool:
        """
        Request human approval for a draft
        
        Args:
            draft: IssueDraft or PRDraft to approve
            
        Returns:
            True if approved, False if rejected
        """
        print("\n" + "=" * 70)
        print(f"[{self.name}] Approval Required")
        print("=" * 70)
        
        # Display draft
        if isinstance(draft, IssueDraft):
            print(f"\nISSUE DRAFT:")
            print(f"Title: {draft.title}")
            print(f"\nBody:\n{draft._format_body()}")
        else:
            print(f"\nPR DRAFT:")
            print(f"Title: {draft.title}")
            print(f"\nBody:\n{draft._format_body()}")
        
        print("\n" + "=" * 70)
        
        # Get approval
        self.approval_pending = True
        while True:
            response = input("\nDo you approve this draft? (yes/no): ").strip().lower()
            if response in ["yes", "y"]:
                self.approval_pending = False
                return True
            elif response in ["no", "n"]:
                self.approval_pending = False
                return False
            else:
                print("Please answer 'yes' or 'no'")
    
    def verify_completeness(self, draft: Union[IssueDraft, PRDraft]) -> ReflectionResult:
        """
        Verify draft is complete and well-formed
        
        Args:
            draft: Draft to verify
            
        Returns:
            ReflectionResult with verdict
        """
        issues = []
        suggestions = []
        
        if isinstance(draft, IssueDraft):
            # Check issue requirements
            if not draft.title or len(draft.title) < 5:
                issues.append("Title too short or missing")
            if not draft.problem_description or len(draft.problem_description) < 20:
                issues.append("Problem description too short or missing")
            if not draft.acceptance_criteria or len(draft.acceptance_criteria) == 0:
                issues.append("No acceptance criteria defined")
            if not draft.evidence:
                suggestions.append("Consider adding evidence/examples")
        
        else:  # PRDraft
            # Check PR requirements
            if not draft.title or len(draft.title) < 5:
                issues.append("Title too short or missing")
            if not draft.summary or len(draft.summary) < 20:
                issues.append("Summary too short or missing")
            if not draft.files_affected:
                issues.append("No files affected listed")
            if not draft.test_plan:
                issues.append("No test plan provided")
            if not draft.behavior_change:
                suggestions.append("Consider describing behavior change")
        
        # Check common issues
        if not draft.labels:
            suggestions.append("Consider adding labels for categorization")
        
        verdict = "PASS" if not issues else "FAIL"
        
        return ReflectionResult(
            verdict=verdict,
            issues=issues,
            suggestions=suggestions,
            confidence=1.0 if not issues else 0.7
        )
    
    def check_safety(self, draft: Union[IssueDraft, PRDraft]) -> ReflectionResult:
        """
        Perform safety checks on draft
        
        Args:
            draft: Draft to check
            
        Returns:
            ReflectionResult with verdict
        """
        issues = []
        suggestions = []
        
        # Combine all text for checking
        if isinstance(draft, IssueDraft):
            all_text = f"{draft.title} {draft.problem_description} {draft.evidence}"
        else:
            all_text = f"{draft.title} {draft.summary} {draft.behavior_change}"
        
        # Check for sensitive data patterns
        sensitive_patterns = [
            "password", "token", "secret", "api_key", "api-key",
            "aws_access", "private_key", "DATABASE_URL"
        ]
        
        for pattern in sensitive_patterns:
            if pattern.lower() in all_text.lower():
                issues.append(f"Potential sensitive data exposure: {pattern}")
        
        verdict = "PASS" if not issues else "FAIL"
        
        return ReflectionResult(
            verdict=verdict,
            issues=issues,
            suggestions=suggestions,
            confidence=1.0
        )
    
    def perform_full_checks(self, draft: Union[IssueDraft, PRDraft]) -> ReflectionResult:
        """
        Perform all safety and completeness checks
        
        Args:
            draft: Draft to check
            
        Returns:
            Combined ReflectionResult
        """
        completeness = self.verify_completeness(draft)
        safety = self.check_safety(draft)
        
        # Combine results
        all_issues = completeness.issues + safety.issues
        all_suggestions = completeness.suggestions + safety.suggestions
        
        verdict = "PASS" if not all_issues else "FAIL"
        
        return ReflectionResult(
            verdict=verdict,
            issues=all_issues,
            suggestions=all_suggestions,
            confidence=min(completeness.confidence, safety.confidence)
        )

def get_gatekeeper() -> GatekeeperAgent:
    """Get Gatekeeper instance"""
    return GatekeeperAgent()
