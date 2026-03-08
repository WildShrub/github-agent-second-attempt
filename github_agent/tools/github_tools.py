"""
GitHub API tools
"""

from typing import Optional, Dict, Any, List
import requests
from config import get_config

class GitHubAPI:
    """GitHub API wrapper"""
    
    def __init__(self, use_mock: bool = False):
        self.config = get_config()
        self.token = self.config.github.token
        self.owner = self.config.github.owner
        self.repo = self.config.github.repo
        self.base_url = "https://api.github.com"
        self.use_mock = use_mock
        
        self.headers = {
            "Authorization": f"token {self.token}" if self.token else "",
            "Accept": "application/vnd.github.v3+json"
        }
    
    def _validate_credentials(self):
        """Validate GitHub credentials are configured"""
        if not self.token:
            raise ValueError("GITHUB_TOKEN environment variable not set")
        if not self.owner or not self.repo:
            raise ValueError("GITHUB_OWNER and GITHUB_REPO environment variables not set")
    
    def create_issue(self, title: str, body: str, labels: List[str] = None) -> Dict[str, Any]:
        """
        Create a GitHub issue
        
        Args:
            title: Issue title
            body: Issue body/description
            labels: List of labels
            
        Returns:
            Created issue data
        """
        self._validate_credentials()
        
        url = f"{self.base_url}/repos/{self.owner}/{self.repo}/issues"
        payload = {
            "title": title,
            "body": body
        }
        if labels:
            payload["labels"] = labels
        
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def create_pull_request(
        self,
        title: str,
        body: str,
        head: str,
        base: str = "main",
        labels: List[str] = None
    ) -> Dict[str, Any]:
        """
        Create a GitHub pull request
        
        Args:
            title: PR title
            body: PR body/description
            head: Source branch
            base: Target branch (default: main)
            labels: List of labels
            
        Returns:
            Created PR data
        """
        self._validate_credentials()
        
        url = f"{self.base_url}/repos/{self.owner}/{self.repo}/pulls"
        payload = {
            "title": title,
            "body": body,
            "head": head,
            "base": base
        }
        
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        result = response.json()
        
        # Add labels if provided
        if labels:
            self.add_labels_to_issue(result["number"], labels)
        
        return result
    
    def get_issue(self, issue_number: int) -> Dict[str, Any]:
        """Get issue details"""
        if self.use_mock:
            return {
                "number": issue_number,
                "title": f"Mock Issue #{issue_number}",
                "body": "This is a mock issue description for testing purposes. It contains some sample text that would normally come from a real GitHub issue.",
                "state": "open",
                "labels": [{"name": "bug"}, {"name": "enhancement"}]
            }
        
        self._validate_credentials()
        
        url = f"{self.base_url}/repos/{self.owner}/{self.repo}/issues/{issue_number}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_pull_request(self, pr_number: int) -> Dict[str, Any]:
        """Get pull request details"""
        self._validate_credentials()
        
        url = f"{self.base_url}/repos/{self.owner}/{self.repo}/pulls/{pr_number}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def add_labels_to_issue(self, issue_number: int, labels: List[str]):
        """Add labels to an issue or PR"""
        self._validate_credentials()
        
        url = f"{self.base_url}/repos/{self.owner}/{self.repo}/issues/{issue_number}/labels"
        response = requests.post(url, json={"labels": labels}, headers=self.headers)
        response.raise_for_status()
    
    def update_issue(self, issue_number: int, title: str = None, body: str = None) -> Dict[str, Any]:
        """Update an issue"""
        self._validate_credentials()
        
        url = f"{self.base_url}/repos/{self.owner}/{self.repo}/issues/{issue_number}"
        payload = {}
        if title:
            payload["title"] = title
        if body:
            payload["body"] = body
        
        response = requests.patch(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def is_authenticated(self) -> bool:
        """Check if authenticated with GitHub"""
        if not self.token:
            return False
        
        try:
            response = requests.get(
                f"{self.base_url}/user",
                headers=self.headers,
                timeout=5
            )
            return response.status_code == 200
        except:
            return False

def get_github_api(use_mock: bool = False) -> GitHubAPI:
    """Get GitHub API instance"""
    return GitHubAPI(use_mock=use_mock)
