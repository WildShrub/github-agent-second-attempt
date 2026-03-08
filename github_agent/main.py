#!/usr/bin/env python3
"""
GitHub Repository CLI Agent
Main CLI interface
"""

import argparse
import sys
from pathlib import Path
from config import load_config, get_config
from tasks import review_changes, draft_issue, draft_pr, improve_issue, improve_pr
from tools.llm import get_llm

def setup_argparse():
    """Setup argument parser"""
    parser = argparse.ArgumentParser(
        description="GitHub Repository CLI Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Review changes
  agent review --base main
  agent review --range HEAD~3..HEAD

  # Draft issue or PR
  agent draft issue --instruction "Add rate limiting to login endpoint"
  agent draft pr --instruction "Refactor duplicated pricing logic"

  # Improve existing
  agent improve issue --number 42
  agent improve pr --number 17

For more information, see README.md
"""
    )
    
    # Global options
    parser.add_argument(
        "-r", "--repo",
        default=".",
        help="Path to git repository (default: current directory)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Review command
    review_parser = subparsers.add_parser(
        "review",
        help="Review code changes"
    )
    review_group = review_parser.add_mutually_exclusive_group(required=True)
    review_group.add_argument(
        "--base",
        help="Base branch to compare against (e.g., 'main')"
    )
    review_group.add_argument(
        "--range",
        help="Commit range to review (e.g., 'HEAD~3..HEAD')"
    )
    
    # Draft command
    draft_parser = subparsers.add_parser(
        "draft",
        help="Draft Issue or PR"
    )
    draft_subparsers = draft_parser.add_subparsers(
        dest="draft_type",
        help="What to draft",
        required=True
    )
    
    # Draft issue subcommand
    issue_parser = draft_subparsers.add_parser("issue")
    issue_parser.add_argument(
        "--instruction",
        required=True,
        help="Instructions for creating the issue"
    )
    
    # Draft PR subcommand
    pr_parser = draft_subparsers.add_parser("pr")
    pr_parser.add_argument(
        "--instruction",
        required=True,
        help="Instructions for creating the PR"
    )
    pr_parser.add_argument(
        "--head",
        default="feature-branch",
        help="Source branch (default: feature-branch)"
    )
    pr_parser.add_argument(
        "--base",
        default="main",
        help="Target branch (default: main)"
    )
    
    # Improve command
    improve_parser = subparsers.add_parser(
        "improve",
        help="Improve existing Issue or PR"
    )
    improve_subparsers = improve_parser.add_subparsers(
        dest="improve_type",
        help="What to improve",
        required=True
    )
    
    # Improve issue subcommand
    improve_issue_parser = improve_subparsers.add_parser("issue")
    improve_issue_parser.add_argument(
        "--number",
        type=int,
        required=True,
        help="Issue number"
    )
    
    # Improve PR subcommand
    improve_pr_parser = improve_subparsers.add_parser("pr")
    improve_pr_parser.add_argument(
        "--number",
        type=int,
        required=True,
        help="PR number"
    )
    
    return parser

def check_ollama():
    """Check if Ollama is available"""
    print("Checking Ollama availability...", end=" ", flush=True)
    llm = get_llm()
    if not llm.is_available():
        print("ERROR")
        print("\n[Error] Cannot connect to Ollama.")
        print("Please make sure Ollama is running:")
        print("  ollama serve")
        return False
    print("OK")
    return True

def main():
    """Main CLI entry point"""
    parser = setup_argparse()
    args = parser.parse_args()
    
    # Setup configuration
    config = load_config(args.repo)
    
    if args.verbose:
        print(f"Repository: {args.repo}")
        print(f"Verbose: {args.verbose}")
    
    # Check Ollama availability
    if not check_ollama():
        return 1
    
    try:
        # Handle review command
        if args.command == "review":
            print("\n[Task: Review Changes]")
            result = review_changes(
                repo_path=args.repo,
                base=args.base if hasattr(args, 'base') else None,
                range_spec=args.range if hasattr(args, 'range') else None
            )
            
            if result.summary:
                print(f"\nDecision: {result.summary.action.value}")
            else:
                print("No changes to review.")
            
            return 0
        
        # Handle draft command
        elif args.command == "draft":
            if args.draft_type == "issue":
                print("\n[Task: Draft Issue]")
                result = draft_issue(
                    instruction=args.instruction,
                    auto_approve=False
                )
                
                if result.approved:
                    print(f"\nIssue created: {result.created_url}")
                    return 0
                elif result.draft:
                    print("\nIssue draft created but not approved.")
                    return 1
                else:
                    print("\nFailed to create issue draft.")
                    return 1
            
            elif args.draft_type == "pr":
                print("\n[Task: Draft PR]")
                result = draft_pr(
                    instruction=args.instruction,
                    head_branch=args.head,
                    base_branch=args.base,
                    auto_approve=False
                )
                
                if result.approved:
                    print(f"\nPR created: {result.created_url}")
                    return 0
                elif result.draft:
                    print("\nPR draft created but not approved.")
                    return 1
                else:
                    print("\nFailed to create PR draft.")
                    return 1
        
        # Handle improve command
        elif args.command == "improve":
            if args.improve_type == "issue":
                print("\n[Task: Improve Issue]")
                result = improve_issue(args.number)
                
                if result.issues_found:
                    print(f"\nFound {len(result.issues_found)} improvement areas.")
                    if result.improved_version:
                        print("Improved version shown above.")
                return 0
            
            elif args.improve_type == "pr":
                print("\n[Task: Improve PR]")
                result = improve_pr(args.number)
                
                if result.issues_found:
                    print(f"\nFound {len(result.issues_found)} improvement areas.")
                    if result.improved_version:
                        print("Improved version shown above.")
                return 0
        
        else:
            parser.print_help()
            return 1
    
    except KeyboardInterrupt:
        print("\n\n[Interrupted] Exiting...")
        return 130
    except Exception as e:
        print(f"\n[Error] {str(e)}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
