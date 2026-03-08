"""
Planner Agent - Decides what action to take
"""

from typing import Optional
from models.schemas import (
    ChangeSummary, ReviewAction, IssueDraft, PRDraft, ChangeCategory, RiskLevel
)
from tools.llm import get_llm
import json

class PlannerAgent:
    """Agent that plans actions based on analysis"""
    
    def __init__(self):
        self.llm = get_llm()
        self.name = "Planner"
    
    def plan_action(self, summary: ChangeSummary) -> ReviewAction:
        """
        Decide what action to take based on analysis
        
        Args:
            summary: ChangeSummary from reviewer
            
        Returns:
            Recommended action
        """
        prompt = f"""You are a senior software architect. Based on the following code change analysis, decide the best action.

ANALYSIS:
- Category: {summary.category.value}
- Risk Level: {summary.risk_level.value}
- Issues Found: {len(summary.issues_found)}
- Issues: {', '.join(summary.issues_found[:3]) if summary.issues_found else 'None'}

Decide on ONE action: create_issue, create_pr, or no_action.

Respond with ONLY the action name, nothing else.
"""
        
        response = self.llm.generate(prompt).strip().lower()
        
        # Map response to action
        if "issue" in response:
            return ReviewAction.CREATE_ISSUE
        elif "pr" in response or "pull" in response:
            return ReviewAction.CREATE_PR
        else:
            return ReviewAction.NO_ACTION
    
    def validate_scope(self, instruction: str) -> bool:
        """
        Validate if an instruction is within scope
        
        Args:
            instruction: User instruction for draft
            
        Returns:
            True if within scope
        """
        prompt = f"""Is this instruction within scope for a GitHub agent?
Instruction: "{instruction}"

Consider:
- Can be implemented with code changes
- Not sensitive (passwords, tokens, etc)
- Not malicious

Respond with ONLY 'yes' or 'no'
"""
        
        response = self.llm.generate(prompt).strip().lower()
        return "yes" in response

def get_planner() -> PlannerAgent:
    """Get Planner instance"""
    return PlannerAgent()
