"""
Git tools for analyzing repositories
"""

import subprocess
from pathlib import Path
from typing import List, Optional, Tuple
from models.schemas import CodeChange
from config import get_config

class GitTools:
    """Git operations wrapper"""
    
    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path)
        if not (self.repo_path / ".git").exists():
            raise ValueError(f"Not a git repository: {repo_path}")
    
    def run_git_command(self, *args) -> str:
        """
        Run a git command in the repository
        
        Args:
            *args: git command arguments
            
        Returns:
            Command output
        """
        cmd = ["git", "-C", str(self.repo_path)] + list(args)
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Git command failed: {e.stderr}")
    
    def get_diff(self, base: Optional[str] = None, range_spec: Optional[str] = None) -> str:
        """
        Get git diff for changes
        
        Args:
            base: Base branch (e.g., 'main')
            range_spec: Commit range (e.g., 'HEAD~3..HEAD')
            
        Returns:
            Git diff output
        """
        if range_spec:
            diff = self.run_git_command("diff", range_spec)
        elif base:
            diff = self.run_git_command("diff", base)
        else:
            diff = self.run_git_command("diff", "HEAD")
        
        return diff
    
    def get_changed_files(self, base: Optional[str] = None, range_spec: Optional[str] = None) -> List[str]:
        """
        Get list of changed files
        
        Args:
            base: Base branch
            range_spec: Commit range
            
        Returns:
            List of file paths
        """
        if range_spec:
            output = self.run_git_command("diff", "--name-only", range_spec)
        elif base:
            output = self.run_git_command("diff", "--name-only", base)
        else:
            output = self.run_git_command("diff", "--name-only", "HEAD")
        
        return [f for f in output.split("\n") if f]
    
    def get_file_content(self, file_path: str, ref: str = "HEAD") -> str:
        """
        Get file content at specific ref
        
        Args:
            file_path: Path to file
            ref: Git reference (default: HEAD)
            
        Returns:
            File content
        """
        try:
            return self.run_git_command("show", f"{ref}:{file_path}")
        except RuntimeError:
            return ""
    
    def get_log(self, max_count: int = 10, range_spec: Optional[str] = None) -> str:
        """
        Get commit log
        
        Args:
            max_count: Maximum number of commits
            range_spec: Commit range
            
        Returns:
            Log output
        """
        if range_spec:
            return self.run_git_command("log", f"-{max_count}", "--oneline", range_spec)
        else:
            return self.run_git_command("log", f"-{max_count}", "--oneline")
    
    def get_current_branch(self) -> str:
        """Get current branch name"""
        return self.run_git_command("rev-parse", "--abbrev-ref", "HEAD")
    
    def get_status(self) -> str:
        """Get git status"""
        return self.run_git_command("status", "--short")
    
    def parse_diff_to_changes(self, diff_output: str) -> List[CodeChange]:
        """
        Parse git diff output into CodeChange objects
        
        Args:
            diff_output: Raw git diff output
            
        Returns:
            List of CodeChange objects
        """
        changes = []
        current_file = None
        lines_added = 0
        lines_removed = 0
        
        for line in diff_output.split("\n"):
            if line.startswith("diff --git"):
                if current_file:
                    changes.append(CodeChange(
                        file_path=current_file,
                        old_content="",  # Full content not captured in simple parse
                        new_content="",
                        lines_added=lines_added,
                        lines_removed=lines_removed,
                        change_type="modified"
                    ))
                current_file = line.split()[-1] if line.split() else None
                lines_added = 0
                lines_removed = 0
            elif line.startswith("+++"):
                current_file = line[6:]
            elif line.startswith("+") and not line.startswith("+++"):
                lines_added += 1
            elif line.startswith("-") and not line.startswith("---"):
                lines_removed += 1
        
        if current_file:
            changes.append(CodeChange(
                file_path=current_file,
                old_content="",
                new_content="",
                lines_added=lines_added,
                lines_removed=lines_removed,
                change_type="modified"
            ))
        
        return changes

def get_git_tools(repo_path: Optional[str] = None) -> GitTools:
    """Get GitTools instance"""
    if repo_path is None:
        repo_path = get_config().repo_path
    return GitTools(repo_path)
