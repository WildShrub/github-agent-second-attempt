"""
Approval workflow management
"""

from typing import Callable, Any
from dataclasses import dataclass

@dataclass
class ApprovalRequest:
    """Request for user approval"""
    title: str
    content: str
    type: str  # "issue", "pr", "action"
    data: Any = None

class ApprovalWorkflow:
    """Manages approval flows"""
    
    def __init__(self):
        self.pending_approvals = []
        self.approved_items = []
        self.rejected_items = []
    
    def request_approval(self, request: ApprovalRequest) -> bool:
        """
        Request user approval
        
        Args:
            request: ApprovalRequest object
            
        Returns:
            True if approved, False if rejected
        """
        print("\n" + "=" * 70)
        print("APPROVAL REQUIRED")
        print("=" * 70)
        print(f"\nTitle: {request.title}")
        print(f"Type: {request.type}")
        print(f"\nContent:\n{request.content}")
        print("\n" + "=" * 70)
        
        while True:
            response = input("\nApprove? (yes/no): ").strip().lower()
            if response in ["yes", "y"]:
                self.approved_items.append(request)
                return True
            elif response in ["no", "n"]:
                self.rejected_items.append(request)
                return False
            else:
                print("Please enter 'yes' or 'no'")
    
    def log_approval(self, request: ApprovalRequest, approved: bool):
        """Log approval decision"""
        status = "APPROVED" if approved else "REJECTED"
        print(f"\n[Approval] {request.type.upper()}: {status}")
    
    def get_approval_summary(self) -> dict:
        """Get summary of approvals"""
        return {
            "approved": len(self.approved_items),
            "rejected": len(self.rejected_items),
            "pending": len(self.pending_approvals)
        }

def get_approval_workflow() -> ApprovalWorkflow:
    """Get ApprovalWorkflow instance"""
    return ApprovalWorkflow()
