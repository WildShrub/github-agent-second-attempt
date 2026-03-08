# GitHub Repository CLI Agent

A sophisticated multi-agent system that collaboratively reviews your code, drafts GitHub issues and pull requests, and improves existing documentation.

## Features

### ✨ Three Core Tasks

#### Task 1: Review Changes
Analyze git diffs and automatically categorize changes, assess risk, and recommend actions.

```bash
# Review changes against main branch
github-agent review --base main

# Review specific commit range
github-agent review --range HEAD~3..HEAD
```

**Agent Pipeline:**
1. **Reviewer** - Analyzes code changes from git diff
2. **Planner** - Validates scope and decides on action
3. **Critic** - Reflects on analysis with evidence checks

#### Task 2: Draft and Create Issue or PR
Draft GitHub issues and PRs from natural language instructions with full human approval.

```bash
# Draft an issue
github-agent draft issue --instruction "Add rate limiting to login endpoint"

# Draft a PR
github-agent draft pr --instruction "Refactor duplicated pricing logic"
```

**Agent Pipeline:**
1. **Planner** - Validates instruction scope
2. **Writer** - Drafts issue/PR with structure
3. **Critic** - Reflects and validates draft
4. **Gatekeeper** - Enforces human approval before creation

#### Task 3: Improve Existing Issue or PR
Analyze existing GitHub issues and PRs, identify gaps, and suggest structural improvements.

```bash
# Improve an issue
github-agent improve issue --number 42

# Improve a PR
github-agent improve pr --number 17
```

**Agent Pipeline:**
1. **Reviewer** - Fetches and analyzes existing content
2. **Critic** - Identifies unclear or missing information
3. **Writer** - Proposes improved structured version

---

## Architecture

### Multi-Agent Pattern (4 Distinct Roles)

```
┌─────────────┐
│  Reviewer   │  Analyzes code and content
└──────┬──────┘
       │
┌──────▼──────────┐
│   Planner       │  Decides what action to take
└──────┬──────────┘
       │
┌──────▼──────────┐
│    Writer       │  Drafts Issues/PRs
└──────┬──────────┘
       │
┌──────▼──────────┐
│  Gatekeeper     │  Enforces approval & safety
└─────────────────┘
```

### Core Patterns

#### 1. **Planning Pattern**
Every task follows a structured planning step:
- Scope validation
- Tool selection
- Action determination

#### 2. **Tool Use Pattern**
Real, evidence-based tools (no fabrication):
- `git diff` - Analyze actual changes
- `git log` - Review commit history
- GitHub API - Fetch and create issues/PRs
- Ollama LLM - ministral-3b for analysis

#### 3. **Reflection Pattern**
Every draft goes through critique:
- Completeness checks
- Safety checks
- Policy validation
- **Produces reflection artifact** showing:
  - Verdict (PASS/FAIL)
  - Issues found
  - Actionable suggestions
  - Confidence score

#### 4. **Multi-Agent Pattern**
Four distinct logical roles:
- **Reviewer**: Code analysis and issue detection
- **Planner**: Scope validation and decision-making
- **Writer**: Content drafting with structure
- **Gatekeeper**: Approval enforcement and safety

Example flow:
```
[Reviewer] Detected 3 issues in security handling
[Planner] Scope validated. Recommend: create_issue
[Writer] Draft issue created.
[Gatekeeper] Reflection verdict: FAIL – missing test plan.
Revision required.
```

---

## Installation

### Prerequisites
- **Python 3.9+**
- **Ollama** running with ministral-3b model
- **Git** repository to analyze
- **GitHub API Token** (for issue/PR creation)

### Setup

1. **Install Ollama**
   ```bash
   # Download from https://ollama.ai
   ollama serve  # Keep this running in another terminal
   ```

2. **Pull ministral-3b model**
   ```bash
   ollama pull ministral-3b
   ```

3. **Install the CLI tool**
   ```bash
   cd github_agent
   pip install -e .
   ```

4. **Verify installation**
   ```bash
   github-agent --help
   ```
   ```

4. **Set environment variables**
   ```bash
   # For GitHub API (optional, needed for creating issues/PRs)
   export GITHUB_TOKEN=your_github_token
   export GITHUB_OWNER=your_username
   export GITHUB_REPO=your_repo_name
   ```

---

## Usage

### CLI Commands

#### Review Changes
```bash
# Against a base branch
python main.py review --base main

# Specific commit range
python main.py review --range HEAD~5..HEAD

# Different repository
python main.py -r /path/to/repo review --base main
```

#### Draft Issue
```bash
python main.py draft issue --instruction "Add input validation to /login endpoint"
```

Output shows:
1. Draft content (for approval)
2. Reflection verdict
3. Completeness check
4. User approval prompt
5. Creation confirmation or rejection

#### Draft PR
```bash
python main.py draft pr \
  --instruction "Refactor payment processing logic" \
  --head feature/payment-refactor \
  --base main
```

#### Improve Existing Issue
```bash
python main.py improve issue --number 42
```

Shows:
- Issues found
- Suggestions for improvement
- Improved structured version

#### Improve Existing PR
```bash
python main.py improve pr --number 17
```

---

## Example Workflows

### Workflow 1: Review and Create Issue

```bash
# Step 1: Review changes
$ python main.py review --base main

[Task: Review] Fetching changes...
[Reviewer] Analyzing code changes...
  - Category: security
  - Risk: high
  - Action: create_issue
  - Issues: 2

[Planner] Validating scope...
  - Planned Action: create_issue

[Critic] Reflecting on analysis...
  - Verdict: PASS
  - Suggestions:
    * Add evidence of vulnerability
    * Link to similar issues

REVIEW SUMMARY
===============================================================
Category: security
Risk Level: high
Recommended Action: create_issue
Files Affected: 3

Issues Found (2):
  - Missing input validation in login handler
  - Unescaped SQL query construction

Recommendations:
  - Add parameterized queries
  - Implement rate limiting
  - Add request logging
===============================================================

# Step 2: Create issue from instruction
$ python main.py draft issue --instruction "Add input validation to login handler"

[Planner] Validating scope...
[Writer] Drafting issue from instruction...
[Critic] Reflecting on draft...
  - Verdict: PASS
[Gatekeeper] Verifying completeness...

======================================================================
[Gatekeeper] Approval Required
======================================================================

ISSUE DRAFT:
Title: Add input validation to login handler

Body:

## Problem Description
The login endpoint does not validate user input before processing...

## Evidence
Input validation missing in routes/auth.py lines 42-65...

## Acceptance Criteria
- [ ] All input fields validated
- [ ] Error messages are user-friendly
- [ ] Rate limiting implemented
- [ ] Unit tests added

## Risk Level
low

======================================================================

Do you approve this draft? (yes/no): yes

[Gatekeeper] Creating issue on GitHub...
[Tool: GitHub] Issue created: https://github.com/user/repo/issues/123
```

### Workflow 2: Improve Existing PR

```bash
$ python main.py improve pr --number 17

[Reviewer] Fetching PR #17...
[Critic] Analyzing PR...
[Critic] Verdict: FAIL

Issues found:
 - No test plan provided
 - Behavior change not documented
 - Missing risk assessment

Suggestions for improvement:
 - Add specific test cases
 - Document breaking changes
 - Assess backwards compatibility

[Writer] Proposing improved version...

IMPROVED VERSION:
======================================================================
Title: Refactor user authentication middleware

Summary:
This PR refactors the authentication middleware to use OAuth2.0
standard flows, improving security and reducing code duplication.

Behavior Change:
- Breaking: Sessions now use JWT tokens instead of encrypted cookies
- Non-breaking: Existing session API is backward-compatible
- Impact: 15% performance improvement

Test Plan:
- Unit tests: Test all OAuth2.0 flows (added 45 tests)
- Integration tests: Test with sample providers (GitHub, Google)
- E2E tests: Verify login flows work unchanged
- Migration test: Verify existing sessions work during rollout
======================================================================
```

---

## Configuration

### Environment Variables

```bash
# GitHub API (optional for read-only tasks)
GITHUB_TOKEN=ghp_xxxxxxxxxxxx          # GitHub personal access token
GITHUB_OWNER=your-username             # Repo owner
GITHUB_REPO=your-repo-name             # Repo name

# Ollama (optional, defaults shown)
OLLAMA_BASE_URL=http://localhost:11434  # Ollama server address
```

### Config File
Edit `config.py` to customize:
- LLM model and parameters
- GitHub API settings
- Repository path

---

## Decision Logic

### Review Action Determination

```python
# Categories
feature, bugfix, refactor, docs, test, chore, security, performance

# Risk Levels
low, medium, high, critical

# Recommended Actions
create_issue   # For bugs/concerns
create_pr      # For improvements
no_action      # For clean, reviewed changes
```

### Safety Checks

The Gatekeeper performs:
1. **Completeness Check** - All required fields present
2. **Safety Check** - No sensitive data exposure
3. **Content Review** - Evidence-based claims
4. **Policy Compliance** - GitHub guidelines

---

## Output Artifacts

### Review Result
```json
{
  "category": "security",
  "risk_level": "high",
  "action": "create_issue",
  "issues_found": ["SQL injection risk", "Missing validation"],
  "evidence": "Unescaped query in routes/db.py:142",
  "recommendations": ["Use parameterized queries", "Add input validation"],
  "reflection": {
    "verdict": "PASS",
    "issues": [],
    "suggestions": []
  }
}
```

### Issue/PR Draft
```json
{
  "title": "Add input validation to login API",
  "body": "## Problem Description\n...",
  "labels": ["bug", "security"],
  "acceptance_criteria": ["...", "..."],
  "risk_level": "low"
}
```

---

## Error Handling

### Common Issues

**Ollama Connection Error**
```
[Error] Cannot connect to Ollama at http://localhost:11434
Make sure Ollama is running: ollama serve
```

**GitHub Token Error**
```
[Error] GITHUB_TOKEN environment variable not set
Required for creating issues/PRs
```

**Repository Error**
```
[Error] Not a git repository: /path/to/repo
```

---

## Limitations

- **No automatic branching** - Head branch must exist
- **No code generation** - Analysis and drafting only
- **LLM-dependent** - Quality depends on ministral-3b responses
- **No parallel processing** - Sequential task execution
- **Local Ollama required** - No cloud LLM integration

---

## Future Enhancements

- [ ] Support multiple LLM providers
- [ ] Automatic branch creation
- [ ] Code snippet generation
- [ ] Inline review comments
- [ ] Integration with GitHub Actions
- [ ] Multi-repo analysis
- [ ] Webhook support

---

## License

MIT License

## Contributing

Contributions welcome! Please ensure:
- Code follows PEP 8
- All agents have clear responsibilities
- Reflection artifacts are produced
- Human approval is enforced
