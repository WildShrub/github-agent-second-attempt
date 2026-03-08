# Quick Start Guide

Get the GitHub Agent running in 5 minutes.

## Prerequisites

- Python 3.9+
- Git
- Ollama (https://ollama.ai)

## Setup

### 1. Install Ollama and Pull Model

```bash
# Download Ollama from https://ollama.ai
# Then in a terminal:
ollama pull ministral-3b
```

**Keep this running in a separate terminal:**
```bash
ollama serve
```

### 2. Install the CLI Tool

```bash
cd github_agent
pip install -e .
```

### 3. Verify Installation

```bash
github-agent --help
```
```

### 3. (Optional) Set GitHub Credentials

For creating issues/PRs:

```bash
export GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx
export GITHUB_OWNER=your-username
export GITHUB_REPO=your-repo-name
```

Get a GitHub token at: https://github.com/settings/tokens
(Needs: repo, issues scopes)

## Try It

### Review Your Code

```bash
# Review changes against main
github-agent review --base main

# Review last 3 commits
github-agent review --range HEAD~3..HEAD
```

#### Using --range for Commit Ranges

The `--range` option lets you review changes between specific commits. This is useful for reviewing work-in-progress or specific sets of changes.

**How to determine what to put after --range:**

1. First, check your git history to see available commits:
   ```bash
   git log --oneline -10  # Shows last 10 commits with short hashes
   ```

2. Identify the start and end commits for your range. The format is `START..END` where:
   - `START` is the older commit (exclusive)
   - `END` is the newer commit (inclusive)

**Examples:**

```bash
# Review last 3 commits (most common)
github-agent review --range HEAD~3..HEAD

# Review changes since a specific commit
github-agent review --range abc1234..HEAD

# Review between two specific commits
github-agent review --range abc1234..def5678

# Review changes in current branch vs main
github-agent review --range main..HEAD

# Review a single commit (use the commit before it)
github-agent review --range HEAD~1..HEAD

# Review last week's commits (if you know the date)
# First find the commit from last week:
git log --oneline --since="1 week ago" | tail -1
# Then use that commit hash as START
```

**Tips:**
- Use `git log --oneline` to see commit messages and hashes
- `HEAD~N` means N commits back from current HEAD
- Ranges are exclusive of START, inclusive of END
- For branch comparisons, use `branch1..branch2` to see what branch2 has that branch1 doesn't

### Draft an Issue

```bash
github-agent draft issue \
  --instruction "Add input validation to login endpoint"
```

Follow the prompts to approve or reject the draft.

### Draft a PR

```bash
github-agent draft pr \
  --instruction "Refactor payment processing" \
  --head feature/payment \
  --base main
```

Follow the prompts to approve.

### Improve an Existing Issue

```bash
github-agent improve issue --number 42
```

## Full Documentation

- **README.md** - Complete usage guide
- **ARCHITECTURE.md** - System design details
- **EXAMPLES.md** - Detailed examples with expected output
- **BUILD_SUMMARY.md** - What was built

## Troubleshooting

### Ollama Connection Error
```
[Error] Cannot connect to Ollama at http://localhost:11434
```

**Solution:** Start Ollama in another terminal:
```bash
ollama serve
```

### Git Repository Error
```
[Error] Not a git repository: .
```

**Solution:** Run from a git repository directory:
```bash
cd path/to/github_agent
github-agent -r "path/to/target/repo" review --base branch-name
```

### GitHub API Error When Creating

```
[Error] GITHUB_TOKEN environment variable not set
```

**Solution:** Set credentials:
```bash
export GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxx
export GITHUB_OWNER=username
export GITHUB_REPO=repo
```

## Key Commands

| Task | Command |
|------|---------|
| Review changes | `python main.py review --base main` |
| Review commit range | `python main.py review --range HEAD~3..HEAD` |
| Draft issue | `python main.py draft issue --instruction "..."` |
| Draft PR | `python main.py draft pr --instruction "..." --head branch --base main` |
| Improve issue | `python main.py improve issue --number 42` |
| Improve PR | `python main.py improve pr --number 17` |
| Help | `python main.py --help` |

## What Happens

### Review Task (Task 1)
1. Agent fetches git diff
2. Reviewer analyzes for issues
3. Risk is assessed
4. Action is recommended
5. Critic validates analysis
6. Summary is shown

### Draft Task (Task 2)
1. Planner validates scope
2. Writer generates draft
3. Critic reflects on draft
4. Gatekeeper checks completeness
5. **You approve or reject**
6. If approved: GitHub API creates it
7. URL is shown

### Improve Task (Task 3)
1. Agent fetches existing issue/PR
2. Critic analyzes for gaps
3. Writer suggests improvements
4. Better version is shown

## Example Workflow

```bash
# 1. Review your changes
$ python main.py review --base main
[Shows analysis and recommendations]

# 2. Create an issue based on findings
$ python main.py draft issue \
    --instruction "Add rate limiting based on security analysis"

[Shows draft]
Do you approve this draft? (yes/no): yes

[Issue created: https://github.com/...]

# 3. Improve it further
$ python main.py improve issue --number 123

[Shows improvement suggestions]
```

## Architecture Highlights

**Four Agent Roles:**
- Reviewer - Analyzes code
- Planner - Makes decisions
- Writer - Drafts content
- Gatekeeper - Approves & verifies

**Four Patterns:**
- Planning Pattern - Structured planning
- Tool Use Pattern - Real git/GitHub tools
- Reflection Pattern - Critique every artifact
- Multi-Agent Pattern - Clear role separation

## Common Use Cases

### Use Case 1: Code Security Review
```bash
python main.py review --base main
# Gets security recommendations
# Can create security issue automatically
```

### Use Case 2: Propose Refactoring
```bash
python main.py draft pr \
  --instruction "Consolidate duplicate payment logic"
# Creates well-structured PR draft
```

### Use Case 3: Improve Issue Clarity
```bash
python main.py improve issue --number 42
# Shows what's missing, proposes better version
```

## Tips

1. **Clear Instructions**: More specific → better results
   - Good: "Add input validation to login endpoint"
   - Bad: "Fix the thing"

2. **Review First**: Run review before drafting related issues

3. **Check Drafts**: Always read the full draft before approving

4. **Use Base Branch**: Specify correct base branch for accurate analysis

5. **Verbose Mode**: Use `-v` for debugging:
   ```bash
   python main.py -v review --base main
   ```

## Next Steps

1. ✅ Set up Ollama and model
2. ✅ Install dependencies
3. ✅ Try a review of your code
4. ✅ Try drafting an issue
5. ✅ Read ARCHITECTURE.md for details
6. ✅ Check EXAMPLES.md for more scenarios

## Need Help?

See the documentation:
- **README.md** - Full feature guide
- **ARCHITECTURE.md** - How it works
- **EXAMPLES.md** - You'll see lots of examples here
- **BUILD_SUMMARY.md** - What was built and why

Enjoy! 🚀
