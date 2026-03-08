"""
Task 1: Review Changes
Analyzes git diff and determines action
"""

from typing import Optional
from models.schemas import ReviewResult, ReviewAction
from tools.git_tools import get_git_tools
from agents.reviewer import get_reviewer
from agents.planner import get_planner
from reflection.critic import get_critic

class ReviewTask:
    """Task for reviewing code changes"""
    
    def __init__(self, repo_path: str = "."):
        self.git = get_git_tools(repo_path)
        self.reviewer = get_reviewer()
        self.planner = get_planner()
        self.critic = get_critic()
    
    def execute(self, base: Optional[str] = None, range_spec: Optional[str] = None) -> ReviewResult:
        """
        Execute review task
        
        Args:
            base: Base branch for comparison (e.g., 'main')
            range_spec: Commit range (e.g., 'HEAD~3..HEAD')
            
        Returns:
            ReviewResult with analysis
        """
        result = ReviewResult()
        
        # Step 1: Get git diff
        print("\n[Task: Review] Fetching changes...")
        result.git_diff = self.git.get_diff(base=base, range_spec=range_spec)
        result.changes = self.git.parse_diff_to_changes(result.git_diff)
        
        if not result.git_diff:
            print("[Task: Review] No changes found.")
            return result
        
        # Step 2: Reviewer analyzes changes
        print("[Reviewer] Analyzing code changes...")
        result.summary = self.reviewer.analyze_changes(
            result.git_diff,
            self.git,
            result.changes
        )
        
        print(f"  - Category: {result.summary.category.value}")
        print(f"  - Risk: {result.summary.risk_level.value}")
        print(f"  - Action: {result.summary.action.value}")
        print(f"  - Issues: {len(result.summary.issues_found)}")
        
        # Step 3: Planner validates action
        print("[Planner] Validating scope...")
        result.summary.action = self.planner.plan_action(result.summary)
        print(f"  - Planned Action: {result.summary.action.value}")
        
        # Step 4: Critic reflects on analysis
        print("[Critic] Reflecting on analysis...")
        result.reflection = self.critic.critique_analysis(result.summary)
        print(f"  - Verdict: {result.reflection.verdict}")
        
        if result.reflection.issues:
            print("  - Issues:")
            for issue in result.reflection.issues:
                print(f"    * {issue}")
        
        if result.reflection.suggestions:
            print("  - Suggestions:")
            for suggestion in result.reflection.suggestions:
                print(f"    * {suggestion}")
        
        # Step 5: Present results
        self._print_summary(result)
        
        return result
    
    def _print_summary(self, result: ReviewResult):
        """Print review summary"""
        print("\n" + "=" * 70)
        print("REVIEW SUMMARY")
        print("=" * 70)
        print(f"Category: {result.summary.category.value}")
        print(f"Risk Level: {result.summary.risk_level.value}")
        print(f"Recommended Action: {result.summary.action.value}")
        print(f"Files Affected: {len(result.summary.files_affected)}")
        
        if result.summary.issues_found:
            print(f"\nIssues Found ({len(result.summary.issues_found)}):")
            for issue in result.summary.issues_found[:5]:
                print(f"  - {issue}")
        
        if result.summary.recommendations:
            print(f"\nRecommendations:")
            for rec in result.summary.recommendations[:3]:
                print(f"  - {rec}")
        
        print("=" * 70)

def review_changes(
    repo_path: str = ".",
    base: Optional[str] = None,
    range_spec: Optional[str] = None
) -> ReviewResult:
    """
    Review code changes
    
    Args:
        repo_path: Path to git repository
        base: Base branch
        range_spec: Commit range
        
    Returns:
        ReviewResult
    """
    task = ReviewTask(repo_path)
    return task.execute(base=base, range_spec=range_spec)
