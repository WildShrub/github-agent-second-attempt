"""
Task 3: Improve Existing Issue or PR
Analyzes and suggests improvements
"""

from models.schemas import ImprovementResult, IssueDraft, PRDraft, RiskLevel
from agents.writer import get_writer
from agents.gatekeeper import get_gatekeeper
from reflection.critic import get_critic
from tools.github_tools import get_github_api

class ImproveTask:
    """Task for improving existing Issues or PRs"""
    
    def __init__(self):
        self.writer = get_writer()
        self.gatekeeper = get_gatekeeper()
        self.critic = get_critic()
        # Use mock mode if no GitHub token is configured
        from config import get_config
        config = get_config()
        use_mock = not config.github.token
        self.github = get_github_api(use_mock=use_mock)
        if use_mock:
            print("[Info] Using mock GitHub data (no GITHUB_TOKEN configured)")
    
    def improve_issue(self, issue_number: int) -> ImprovementResult:
        """
        Analyze and improve an existing issue
        
        Args:
            issue_number: GitHub issue number
            
        Returns:
            ImprovementResult
        """
        result = ImprovementResult(
            original_number=issue_number,
            type="issue",
            issues_found=[]
        )
        
        print(f"\n[Reviewer] Fetching issue #{issue_number}...")
        try:
            issue_data = self.github.get_issue(issue_number)
        except Exception as e:
            print(f"[Error] Failed to fetch issue: {str(e)}")
            return result
        
        # Analyze existing issue
        print("[Critic] Analyzing issue...")
        
        # Create IssueDraft from existing data
        existing = IssueDraft(
            title=issue_data.get("title", ""),
            problem_description=issue_data.get("body", ""),
            evidence="",
            acceptance_criteria=[],
            risk_level=RiskLevel.MEDIUM
        )
        
        # Critique the existing issue
        result.reflection = self.critic.critique_issue_draft(existing)
        result.issues_found = result.reflection.issues
        
        print(f"[Critic] Verdict: {result.reflection.verdict}")
        
        if result.reflection.issues:
            print("Issues found:")
            for issue in result.reflection.issues:
                print(f"  - {issue}")
        
        if result.reflection.suggestions:
            print("\nSuggestions for improvement:")
            for suggestion in result.reflection.suggestions:
                print(f"  - {suggestion}")
        
        # Generate improved version
        if result.reflection.issues or result.reflection.suggestions:
            print("\n[Writer] Proposing improved version...")
            
            prompt = f"""Based on the following feedback about a GitHub issue, suggest an improved version.

ORIGINAL ISSUE:
Title: {existing.title}
Body: {existing.problem_description[:500]}

FEEDBACK:
Issues: {result.reflection.issues}
Suggestions: {result.reflection.suggestions}

Create an improved GitHub issue in JSON format with well-defined:
- title (clear and specific)
- problem_description (detailed and evidence-based)
- evidence (with examples or references)
- acceptance_criteria (specific and measurable)

Output ONLY valid JSON.
"""
            
            response = self.writer.llm.generate(prompt)
            
            try:
                import json
                data = json.loads(response)
                
                #from models.schemas import RiskLevel
                result.improved_version = IssueDraft(
                    title=data.get("title", existing.title),
                    problem_description=data.get("problem_description", ""),
                    evidence=data.get("evidence", ""),
                    acceptance_criteria=data.get("acceptance_criteria", []),
                    risk_level=RiskLevel.MEDIUM
                )
                
                print("\nIMPROVED VERSION:")
                print("=" * 70)
                print(f"Title: {result.improved_version.title}")
                print(f"\nDescription:\n{result.improved_version.problem_description}")
                print(f"\nEvidence:\n{result.improved_version.evidence}")
                print(f"\nAcceptance Criteria:")
                for criterion in result.improved_version.acceptance_criteria:
                    print(f"  - {criterion}")
                print("=" * 70)
            except:
                print("[Error] Failed to generate improved version")
        
        return result
    
    def improve_pr(self, pr_number: int) -> ImprovementResult:
        """
        Analyze and improve an existing PR
        
        Args:
            pr_number: GitHub PR number
            
        Returns:
            ImprovementResult
        """
        result = ImprovementResult(
            original_number=pr_number,
            type="pr",
            issues_found=[]
        )
        
        print(f"\n[Reviewer] Fetching PR #{pr_number}...")
        try:
            pr_data = self.github.get_pull_request(pr_number)
        except Exception as e:
            print(f"[Error] Failed to fetch PR: {str(e)}")
            return result
        
        # Analyze existing PR
        print("[Critic] Analyzing PR...")
        
        # Create PRDraft from existing data
        existing = PRDraft(
            title=pr_data.get("title", ""),
            summary=pr_data.get("body", ""),
            files_affected=[],
            behavior_change="",
            test_plan="",
            risk_level=RiskLevel.MEDIUM
        )
        
        # Critique the existing PR
        result.reflection = self.critic.critique_pr_draft(existing)
        result.issues_found = result.reflection.issues
        
        print(f"[Critic] Verdict: {result.reflection.verdict}")
        
        if result.reflection.issues:
            print("Issues found:")
            for issue in result.reflection.issues:
                print(f"  - {issue}")
        
        if result.reflection.suggestions:
            print("\nSuggestions for improvement:")
            for suggestion in result.reflection.suggestions:
                print(f"  - {suggestion}")
        
        # Generate improved version
        if result.reflection.issues or result.reflection.suggestions:
            print("\n[Writer] Proposing improved version...")
            
            prompt = f"""Based on the following feedback about a GitHub PR, suggest an improved version.

ORIGINAL PR:
Title: {existing.title}
Summary: {existing.summary[:500]}

FEEDBACK:
Issues: {result.reflection.issues}
Suggestions: {result.reflection.suggestions}

Create an improved GitHub PR description in JSON format with exactly these fields:
- title: string (clear and specific title)
- summary: string (detailed description of what and why)
- files_affected: array of strings (list of changed files)
- behavior_change: string (how behavior changes)
- test_plan: string (how to test the changes)

Example format:
{{
  "title": "Add user authentication feature",
  "summary": "This PR adds user authentication to improve security",
  "files_affected": ["auth.py", "login.py", "tests/test_auth.py"],
  "behavior_change": "Users must now log in before accessing protected resources",
  "test_plan": "Run authentication tests and verify login flow works"
}}

Output ONLY valid JSON with no additional text.
"""
            
            response = self.writer.llm.generate(prompt)
            
            try:
                data = self.writer.llm.generate_json(prompt)
                
                result.improved_version = PRDraft(
                    title=data.get("title", existing.title),
                    summary=data.get("summary", ""),
                    files_affected=data.get("files_affected", []),
                    behavior_change=data.get("behavior_change", ""),
                    test_plan=data.get("test_plan", ""),
                    risk_level=RiskLevel.MEDIUM
                )
                
                print("\nIMPROVED VERSION:")
                print("=" * 70)
                print(f"Title: {result.improved_version.title}")
                print(f"\nSummary:\n{result.improved_version.summary}")
                print(f"\nBehavior Change:\n{result.improved_version.behavior_change}")
                print(f"\nTest Plan:\n{result.improved_version.test_plan}")
                print("=" * 70)
            except:
                print("[Error] Failed to generate improved version")
        
        return result

def improve_issue(issue_number: int) -> ImprovementResult:
    """Improve an existing GitHub issue"""
    task = ImproveTask()
    return task.improve_issue(issue_number)

def improve_pr(pr_number: int) -> ImprovementResult:
    """Improve an existing GitHub PR"""
    task = ImproveTask()
    return task.improve_pr(pr_number)
