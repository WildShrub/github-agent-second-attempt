"""
Task 2: Draft and Create Issue or PR
Creates drafts with human approval
"""

from typing import Optional, Union
from models.schemas import IssueDraft, PRDraft, DraftResult
from agents.writer import get_writer
from agents.planner import get_planner
from agents.gatekeeper import get_gatekeeper
from reflection.critic import get_critic
from tools.github_tools import get_github_api

class DraftTask:
    """Task for drafting and creating Issues or PRs"""
    
    def __init__(self):
        self.writer = get_writer()
        self.planner = get_planner()
        self.gatekeeper = get_gatekeeper()
        self.critic = get_critic()
        self.github = get_github_api()
    
    def draft_issue(self, instruction: str) -> IssueDraft:
        """
        Draft a GitHub issue from instruction
        
        Args:
            instruction: Description of issue to create
            
        Returns:
            IssueDraft object
        """
        print(f"\n[Planner] Validating scope...")
        if not self.planner.validate_scope(instruction):
            print("[Planner] Instruction is out of scope. Aborting.")
            return None
        
        print(f"[Writer] Drafting issue from instruction...")
        draft = self.writer.draft_issue_from_instruction(instruction)
        
        return draft
    
    def draft_pr(self, instruction: str) -> PRDraft:
        """
        Draft a GitHub PR from instruction
        
        Args:
            instruction: Description of PR to create
            
        Returns:
            PRDraft object
        """
        print(f"\n[Planner] Validating scope...")
        if not self.planner.validate_scope(instruction):
            print("[Planner] Instruction is out of scope. Aborting.")
            return None
        
        print(f"[Writer] Drafting PR from instruction...")
        draft = self.writer.draft_pr_from_instruction(instruction)
        
        return draft
    
    def process_issue_draft(
        self,
        instruction: str,
        auto_approve: bool = False
    ) -> DraftResult:
        """
        Draft and optionally create a GitHub issue
        
        Args:
            instruction: Issue description
            auto_approve: Skip approval if True (for testing)
            
        Returns:
            DraftResult
        """
        result = DraftResult()
        
        # Draft issue
        draft = self.draft_issue(instruction)
        if not draft:
            return result
        
        result.draft = draft
        
        # Reflect on draft
        print("\n[Critic] Reflecting on draft...")
        result.reflection = self.critic.critique_issue_draft(draft)
        print(f"  - Verdict: {result.reflection.verdict}")
        
        if result.reflection.verdict == "FAIL":
            print("  - Issues found:")
            for issue in result.reflection.issues:
                print(f"    * {issue}")
            print("[Gatekeeper] Cannot proceed with failed reflection.")
            return result
        
        # Gatekeeper verifies completeness
        print("\n[Gatekeeper] Verifying completeness...")
        completeness = self.gatekeeper.verify_completeness(draft)
        
        if completeness.verdict == "FAIL":
            print(f"  - Issues:")
            for issue in completeness.issues:
                print(f"    * {issue}")
            print("[Gatekeeper] Cannot proceed with incomplete draft.")
            return result
        
        # Request approval
        print("\n[Gatekeeper] Requesting approval...")
        if auto_approve or self.gatekeeper.request_approval(draft):
            result.approved = True
            print(f"\n[Gatekeeper] Creating issue on GitHub...")
            
            try:
                issue_data = self.github.create_issue(
                    title=draft.title,
                    body=draft._format_body(),
                    labels=draft.labels
                )
                result.created_url = issue_data.get("html_url")
                print(f"[Tool: GitHub] Issue created: {result.created_url}")
            except Exception as e:
                print(f"[Error] Failed to create issue: {str(e)}")
                result.approved = False
        else:
            print("[Gatekeeper] Draft rejected. No changes made.")
        
        return result
    
    def process_pr_draft(
        self,
        instruction: str,
        head_branch: str = "feature-branch",
        base_branch: str = "main",
        auto_approve: bool = False
    ) -> DraftResult:
        """
        Draft and optionally create a GitHub PR
        
        Args:
            instruction: PR description
            head_branch: Source branch
            base_branch: Target branch
            auto_approve: Skip approval if True (for testing)
            
        Returns:
            DraftResult
        """
        result = DraftResult()
        
        # Draft PR
        draft = self.draft_pr(instruction)
        if not draft:
            return result
        
        result.draft = draft
        
        # Reflect on draft
        print("\n[Critic] Reflecting on draft...")
        result.reflection = self.critic.critique_pr_draft(draft)
        print(f"  - Verdict: {result.reflection.verdict}")
        
        if result.reflection.verdict == "FAIL":
            print("  - Issues found:")
            for issue in result.reflection.issues:
                print(f"    * {issue}")
            print("[Gatekeeper] Cannot proceed with failed reflection.")
            return result
        
        # Gatekeeper verifies completeness
        print("\n[Gatekeeper] Verifying completeness...")
        completeness = self.gatekeeper.verify_completeness(draft)
        
        if completeness.verdict == "FAIL":
            print(f"  - Issues:")
            for issue in completeness.issues:
                print(f"    * {issue}")
            print("[Gatekeeper] Cannot proceed with incomplete draft.")
            return result
        
        # Request approval
        print("\n[Gatekeeper] Requesting approval...")
        if auto_approve or self.gatekeeper.request_approval(draft):
            result.approved = True
            print(f"\n[Gatekeeper] Creating pull request on GitHub...")
            
            try:
                pr_data = self.github.create_pull_request(
                    title=draft.title,
                    body=draft._format_body(),
                    head=head_branch,
                    base=base_branch,
                    labels=draft.labels
                )
                result.created_url = pr_data.get("html_url")
                print(f"[Tool: GitHub] PR created: {result.created_url}")
            except Exception as e:
                print(f"[Error] Failed to create PR: {str(e)}")
                result.approved = False
        else:
            print("[Gatekeeper] Draft rejected. No changes made.")
        
        return result

def draft_issue(instruction: str, auto_approve: bool = False) -> DraftResult:
    """Draft and create an issue"""
    task = DraftTask()
    return task.process_issue_draft(instruction, auto_approve)

def draft_pr(
    instruction: str,
    head_branch: str = "feature-branch",
    base_branch: str = "main",
    auto_approve: bool = False
) -> DraftResult:
    """Draft and create a PR"""
    task = DraftTask()
    return task.process_pr_draft(instruction, head_branch, base_branch, auto_approve)
