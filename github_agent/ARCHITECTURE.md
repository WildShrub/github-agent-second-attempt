# GitHub Agent Architecture

## System Overview

The GitHub Repository CLI Agent is a multi-agent system designed to collaboratively review code, draft GitHub issues/PRs, and improve existing documentation using a local `ministral-3b` LLM.

```
┌─────────────────────────────────────────────────────────────┐
│                     CLI Interface                            │
│              (main.py - ArgumentParser)                      │
└───────────────────────┬─────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
   ┌─────────┐    ┌──────────┐    ┌─────────────┐
   │  Review │    │  Draft   │    │  Improve    │
   │ Changes │    │Issue/PR  │    │ Issue/PR    │
   └────┬────┘    └────┬─────┘    └──────┬──────┘
        │              │                 │
        └──────────────┼─────────────────┘
                       │
        ┌──────────────▼──────────────┐
        │    Agent Collaboration      │
        │  (Reviewer, Planner,        │
        │  Writer, Gatekeeper)        │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │     Tool Layer              │
        │  (Git, GitHub, LLM)         │
        └─────────────────────────────┘
```

---

## Core Patterns

### 1. Planning Pattern

Every task execution starts with **structured planning**:

```python
Task Execution Flow:
├── Scope Validation
├── Requirement Analysis
├── Tool Selection
└── Action Determination
```

**Example:**
```
[Planner] Validating scope...
[Planner] Is "Add rate limiting" within scope?
  ✓ Can be implemented with code
  ✓ Not sensitive
  ✓ Not malicious
[Planner] Scope validated.
```

### 2. Tool Use Pattern

All decisions are **evidence-based using real tools**:

```python
Git Tools:
├── git diff (get changes)
├── git log (see history)
└── git show (inspect files)

GitHub Tools:
├── get_issue (fetch data)
├── create_issue (create with approval)
└── get_pull_request (analyze PR)

LLM Tools:
├── Ollama API (ministral-3b)
└── JSON responses (structured output)
```

**No fabricated content** - Every claim backed by tool output.

### 3. Reflection Pattern

Every artifact goes through **critical reflection**:

```
Draft Created
    │
    ▼
┌──────────────────┐
│ Critic Agent     │  ← Separate logical role
│                  │
│ Checks:          │
│ - Completeness   │
│ - Safety         │
│ - Evidence       │
│ - Policy         │
└────────┬─────────┘
         │
    ┌────▼─────┐
    │ Verdict   │
    │ PASS/FAIL │
    └───────────┘
```

**Produces Reflection Artifact:**
```json
{
  "verdict": "PASS",
  "issues": [],
  "suggestions": ["Add evidence", "Link to docs"],
  "confidence": 0.95
}
```

### 4. Multi-Agent Pattern

Four **distinct logical roles** with clear responsibilities:

```
┌─────────────────────────────────────────────────────────┐
│                     Reviewer                            │
│  Analyzes code/content, identifies issues/opportunities│
│  - Reads git diff                                       │
│  - Analyzes patterns                                    │
│  - Categorizes changes                                  │
│  - Assesses risk                                        │
└─────────────┬───────────────────────────────────────────┘
              │
┌─────────────▼───────────────────────────────────────────┐
│                      Planner                            │
│  Decides what action to take                            │
│  - Validates scope                                      │
│  - Determines action (issue/PR/none)                    │
│  - Sequences operations                                 │
└─────────────┬───────────────────────────────────────────┘
              │
┌─────────────▼───────────────────────────────────────────┐
│                      Writer                             │
│  Drafts structured Issues and PRs                       │
│  - Generates titles                                     │
│  - Writes descriptions                                  │
│  - Formats acceptance criteria                          │
│  - Structures test plans                                │
└─────────────┬───────────────────────────────────────────┘
              │
┌─────────────▼───────────────────────────────────────────┐
│                    Gatekeeper                           │
│  Enforces approvals and safety                          │
│  - Completeness validation                              │
│  - Safety checks (no secrets)                           │
│  - Requests human approval                              │
│  - Only gate allows creation                            │
└─────────────────────────────────────────────────────────┘
```

---

## Task Implementations

### Task 1: Review Changes

**File:** `tasks/review.py`

**Pipeline:**
```
1. Git Diff Fetch
   ├── Get changes (base branch or range)
   └── Parse to CodeChange objects
   
2. Reviewer Analysis
   ├── LLM analyzes diff
   ├── Categorizes (feature/bugfix/etc)
   ├── Assesses risk
   └── Identifies issues
   
3. Planner Decision
   ├── Validates analysis
   ├── Determines action
   └── Sequences next steps
   
4. Critic Reflection
   ├── Validates evidence
   ├── Checks for unsupported claims
   └── Produces reflection artifact
   
5. Present Results
   └── Show summary to user
```

**Output:**
```
ReviewResult {
  git_diff: str
  changes: List[CodeChange]
  summary: ChangeSummary {
    category: ChangeCategory
    risk_level: RiskLevel
    action: ReviewAction
    issues_found: List[str]
    evidence: str
    recommendations: List[str]
  }
  reflection: ReflectionResult
}
```

### Task 2: Draft and Create Issue or PR

**File:** `tasks/draft.py`

**Pipeline:**
```
1. Planner Scope Validation
   └── "Is this within scope?"
   
2. Writer Draft Creation
   ├── Generates title
   ├── Writes description
   ├── Adds structured sections
   └── Includes acceptance criteria
   
3. Critic Reflection
   ├── Is draft complete?
   ├── Is draft safe?
   └── PASS/FAIL verdict
   
4. Gatekeeper Verification
   ├── Completeness check
   ├── Safety check
   └── Human approval request
   
5. Gatekeeper Creation
   ├── GitHub API call
   └── Log result
```

**Example Transcript:**
```
[Planner] Scope validated.
[Writer] Draft PR created.
[Critic] Reflecting on draft...
  - Verdict: FAIL – missing test plan.
[Gatekeeper] Cannot proceed with failed reflection.
Revision required.
```

### Task 3: Improve Existing Issue or PR

**File:** `tasks/improve.py`

**Pipeline:**
```
1. Reviewer Fetches Content
   ├── GitHub API get_issue/get_pr
   └── Creates draft from existing
   
2. Critic Analyzes
   ├── Identifies gaps
   ├── Detects vague language
   ├── Checks acceptance criteria
   └── Produces improvement suggestions
   
3. Writer Proposes Improved Version
   ├── LLM generates better version
   ├── More specific titles
   ├── Better structure
   └── Clearer acceptance criteria
   
4. Present Results
   ├── Show issues found
   ├── Show suggestions
   └── Show improved version
```

---

## Agent Implementations

### Reviewer Agent
**File:** `agents/reviewer.py`

**Responsibilities:**
- Analyzes code changes and content
- Identifies issues, risks, and opportunities
- Categorizes changes
- Assesses risk levels

**Key Method:**
```python
def analyze_changes(
    git_diff: str, 
    git_tools: GitTools,
    changes: list
) -> ChangeSummary:
    # 1. Create analysis prompt
    # 2. Call LLM
    # 3. Parse response to ChangeSummary
    # 4. Return structured result
```

### Planner Agent
**File:** `agents/planner.py`

**Responsibilities:**
- Validates instruction scope
- Determines actions
- Sequences operations

**Key Methods:**
```python
def plan_action(summary: ChangeSummary) -> ReviewAction:
    # Decides: create_issue, create_pr, or no_action

def validate_scope(instruction: str) -> bool:
    # Ensures instruction is within bounds
```

### Writer Agent
**File:** `agents/writer.py`

**Responsibilities:**
- Drafts GitHub issues from instructions
- Drafts GitHub PRs from instructions
- Improves drafts based on feedback

**Key Methods:**
```python
def draft_issue_from_instruction(instruction: str) -> IssueDraft
def draft_pr_from_instruction(instruction: str) -> PRDraft
def improve_issue_draft(issue: IssueDraft, feedback: list) -> IssueDraft
def improve_pr_draft(pr: PRDraft, feedback: list) -> PRDraft
```

### Gatekeeper Agent
**File:** `agents/gatekeeper.py`

**Responsibilities:**
- Enforces human approval
- Performs safety checks
- Verifies completeness
- Prevents unsafe operations

**Key Methods:**
```python
def request_approval(draft: Union[IssueDraft, PRDraft]) -> bool:
    # Displays draft, gets user yes/no

def verify_completeness(draft: Union[IssueDraft, PRDraft]) -> ReflectionResult:
    # Checks all required fields present

def check_safety(draft: Union[IssueDraft, PRDraft]) -> ReflectionResult:
    # Checks for secrets, sensitive patterns

def perform_full_checks(draft: Union[IssueDraft, PRDraft]) -> ReflectionResult:
    # Runs all checks, returns combined result
```

---

## Tool Layer

### LLM Interface
**File:** `tools/llm.py`

```python
class OllamaLLM:
    def generate(prompt: str) -> str:
        # Send to ministrall-3b via Ollama API
        # Returns text response
    
    def generate_json(prompt: str) -> dict:
        # Extracts JSON from LLM response
    
    def is_available() -> bool:
        # Checks if Ollama is running
```

### Git Tools
**File:** `tools/git_tools.py`

```python
class GitTools:
    def get_diff(base: str = None, range_spec: str = None) -> str:
        # Returns git diff output
    
    def get_changed_files(base: str = None, range_spec: str = None) -> List[str]:
        # Returns list of changed files
    
    def get_file_content(file_path: str, ref: str = "HEAD") -> str:
        # Gets file content at specific ref
    
    def parse_diff_to_changes(diff: str) -> List[CodeChange]:
        # Parses diff into structured objects
```

### GitHub Tools
**File:** `tools/github_tools.py`

```python
class GitHubAPI:
    def create_issue(title: str, body: str, labels: List[str]) -> dict:
        # Creates issue via GitHub API
    
    def create_pull_request(title: str, body: str, head: str, base: str) -> dict:
        # Creates PR via GitHub API
    
    def get_issue(issue_number: int) -> dict:
        # Fetches issue data
    
    def get_pull_request(pr_number: int) -> dict:
        # Fetches PR data
```

---

## Data Models

**File:** `models/schemas.py`

### Core Enums
```python
class ChangeCategory(str, Enum):
    FEATURE, BUGFIX, REFACTOR, DOCS, TEST, 
    CHORE, SECURITY, PERFORMANCE

class RiskLevel(str, Enum):
    LOW, MEDIUM, HIGH, CRITICAL

class ReviewAction(str, Enum):
    CREATE_ISSUE, CREATE_PR, NO_ACTION
```

### Key Data Classes
```python
@dataclass
class CodeChange:
    file_path: str
    old_content: str
    new_content: str
    lines_added: int
    lines_removed: int

@dataclass
class ChangeSummary:
    category: ChangeCategory
    risk_level: RiskLevel
    action: ReviewAction
    issues_found: List[str]
    evidence: str
    recommendations: List[str]

@dataclass
class IssueDraft:
    title: str
    problem_description: str
    evidence: str
    acceptance_criteria: List[str]
    risk_level: RiskLevel
    labels: List[str]

@dataclass
class PRDraft:
    title: str
    summary: str
    files_affected: List[str]
    behavior_change: str
    test_plan: str
    risk_level: RiskLevel
    labels: List[str]

@dataclass
class ReflectionResult:
    verdict: str  # "PASS" or "FAIL"
    issues: List[str]
    suggestions: List[str]
    confidence: float
```

---

## CLI Interface

**File:** `main.py`

```
GitHub Repository CLI Agent

Commands:
  review      Review code changes
  draft       Draft Issue or PR
  improve     Improve existing Issue or PR

Subcommands:
  draft issue --instruction "..."
  draft pr --instruction "..." --head branch --base main
  improve issue --number N
  improve pr --number N

Global Options:
  -r, --repo        Repository path (default: .)
  -v, --verbose     Verbose output
```

---

## Example: Complete Review Workflow

```bash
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

REVIEW SUMMARY
═════════════════════════════════════════════════════════════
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
═════════════════════════════════════════════════════════════
```

---

## Example: Complete Draft and Create Workflow

```bash
$ python main.py draft issue --instruction "Add input validation to login"

[Planner] Validating scope...
[Writer] Drafting issue from instruction...
[Critic] Reflecting on draft...
  - Verdict: PASS

[Gatekeeper] Verifying completeness...

═════════════════════════════════════════════════════════════
[Gatekeeper] Approval Required
═════════════════════════════════════════════════════════════

ISSUE DRAFT:
Title: Add input validation to login handler

## Problem Description
The login endpoint does not validate user input...

## Evidence
Missing validation in routes/auth.py lines 42-65

## Acceptance Criteria
- [ ] All input fields validated
- [ ] Error messages user-friendly
- [ ] Rate limiting implemented
- [ ] Unit tests added

## Risk Level
low

═════════════════════════════════════════════════════════════

Do you approve this draft? (yes/no): yes

[Gatekeeper] Creating issue on GitHub...
[Tool: GitHub] Issue created: https://github.com/user/repo/issues/42
```

---

## Design Decisions

### Why Four Agents?

1. **Reviewer** - Specialized in analysis
2. **Planner** - Specialized in decisions
3. **Writer** - Specialized in drafting
4. **Gatekeeper** - Specialized in safety/approval

This separation ensures:
- **Single Responsibility** - Each agent has one clear job
- **Testability** - Each can be tested independently
- **Extensibility** - Easy to add new roles
- **Auditability** - Clear who did what

### Why Reflection Pattern?

- Validates every artifact before action
- Catches incompleteness before creation
- Documents decision reasoning
- Produces audit trail

### Why Human Approval?

- Prevents unintended creations
- Allows for review/feedback
- Empowers user control
- Ensures accountability

### Why Ollama + ministral-3b?

- Local execution (privacy)
- No API costs
- Fast inference
- Good code understanding

---

## Configuration

**File:** `config.py`

```python
@dataclass
class LLMConfig:
    model_name: str = "ministral-3b"
    base_url: str = "http://localhost:11434"
    temperature: float = 0.3  # Conservative
    top_p: float = 0.9
    timeout: int = 120

@dataclass
class GitHubConfig:
    token: str = os.getenv("GITHUB_TOKEN", "")
    owner: str = os.getenv("GITHUB_OWNER", "")
    repo: str = os.getenv("GITHUB_REPO", "")

@dataclass
class AgentConfig:
    llm: LLMConfig
    github: GitHubConfig
    repo_path: str = "."
    verbose: bool = True
```

---

## Error Handling Strategy

1. **Ollama Connection** - Check before starting
2. **Git Repository** - Validate on init
3. **GitHub API** - Handle auth errors gracefully
4. **LLM Parsing** - Fallback to safe defaults
5. **User Approval** - Safe abort on rejection

---

## Extensibility Points

### Add New Task
1. Create `tasks/new_task.py`
2. Implement task class with agents
3. Add CLI subcommand
4. Follow pattern: Plan → Analyze → Reflect → Approve

### Add New Agent Role
1. Create `agents/new_agent.py`
2. Define responsibilities
3. Implement key methods
4. Integrate into existing pipelines

### Add New Tool
1. Create in `tools/new_tool.py`
2. Implement interface methods
3. Add error handling
4. Update relevant agents

---

## Limitations & Constraints

- **No async** - Sequential processing
- **No caching** - Each call to LLM
- **Local only** - ministral-3b on local Ollama
- **No branching** - Must provide existing branch
- **English only** - Prompts in English
- **Git only** - Doesn't support other VCS

---

## Testing Considerations

Test each agent independently:
- Reviewer: Various diff types
- Planner: Scope boundaries
- Writer: Draft quality
- Gatekeeper: Safety checks

Test integrations:
- Review → Create Issue flow
- Draft → Approval flow
- Improve → Suggestion flow

Test tools:
- Ollama availability
- Git command parsing
- GitHub API errors
