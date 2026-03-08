# GitHub Agent - Complete File Manifest

## Quick Navigation

### 🚀 Getting Started
- **QUICKSTART.md** - Get running in 5 minutes
- **README.md** - Complete user guide with examples
- **EXAMPLES.md** - Detailed usage examples with expected output

### 📐 Architecture & Design
- **ARCHITECTURE.md** - Detailed system design, data models, extensions
- **PATTERNS.md** - How each required pattern is implemented
- **BUILD_SUMMARY.md** - Overview of what was built

---

## File Structure

### Core Application

```
github_agent/
├── config.py                    # Configuration (LLM, GitHub API)
├── main.py                      # CLI entry point with argparse
└── requirements.txt             # Python dependencies
```

### Agents (Multi-Agent Pattern)

```
agents/
├── __init__.py
├── reviewer.py                  # Analyzes code changes
├── planner.py                   # Decides what action to take
├── writer.py                    # Drafts issues and PRs
└── gatekeeper.py               # Enforces approvals and safety
```

**Reviewer:** `agents/reviewer.py`
- Analyzes git diffs
- Identifies issues
- Assesses risk (low/medium/high/critical)
- Categorizes changes (feature/bugfix/security/etc.)
- Returns ChangeSummary with evidence

**Planner:** `agents/planner.py`
- Validates scope of instructions
- Decides action (create_issue, create_pr, no_action)
- Sequences operations

**Writer:** `agents/writer.py`
- Drafts issues from instructions
- Drafts PRs from instructions
- Improves drafts based on feedback
- Generates structured content

**Gatekeeper:** `agents/gatekeeper.py`
- Requests human approval (interactive)
- Verifies draft completeness
- Checks safety (no secrets/passwords)
- Prevents creation without approval
- Only agent that can trigger creation

### Tools (Real Tool Integration)

```
tools/
├── __init__.py
├── llm.py                       # Ollama + ministral-3b interface
├── git_tools.py                 # Git command wrapper
└── github_tools.py              # GitHub REST API wrapper
```

**LLM:** `tools/llm.py`
- Connects to Ollama
- Uses ministral-3b model
- Supports text and JSON generation
- Checks availability

**GitTools:** `tools/git_tools.py`
- Runs git commands (diff, log, show)
- Parses diffs to CodeChange objects
- Gets file content at specific refs
- No fabricated content

**GitHubAPI:** `tools/github_tools.py`
- Creates issues via GitHub API
- Creates PRs via GitHub API
- Fetches issue/PR data
- Adds labels

### Data Models

```
models/
├── __init__.py
└── schemas.py                   # Data classes and enums
```

**Enums:**
- `ChangeCategory` - feature, bugfix, refactor, security, etc.
- `RiskLevel` - low, medium, high, critical
- `ReviewAction` - create_issue, create_pr, no_action

**Data Classes:**
- `CodeChange` - Single file change
- `ChangeSummary` - Complete review analysis
- `IssueDraft` - GitHub issue draft
- `PRDraft` - GitHub PR draft
- `ReflectionResult` - Critique verdict
- `ReviewResult` - Task 1 output
- `DraftResult` - Task 2 output
- `ImprovementResult` - Task 3 output

### Tasks (Three Core Tasks)

```
tasks/
├── __init__.py
├── review.py                    # Task 1: Review changes
├── draft.py                     # Task 2: Draft and create
└── improve.py                   # Task 3: Improve existing
```

**Task 1 - Review:** `tasks/review.py`
- Analyzes git diff
- Identifies issues and risks
- Assesses risk level
- Recommends action
- Reflects on analysis

**Task 2 - Draft:** `tasks/draft.py`
- Drafts from instruction
- Reflects on draft
- Requests human approval
- Creates on GitHub (with approval)
- Safe abort on rejection

**Task 3 - Improve:** `tasks/improve.py`
- Fetches existing issue/PR
- Analyzes for gaps
- Proposes improvements
- Shows better version

### Reflection (Critique Engine)

```
reflection/
├── __init__.py
└── critic.py                    # Critique agent
```

**Critic:** `reflection/critic.py`
- Critiques issue drafts
- Critiques PR drafts
- Critiques analysis summaries
- Produces verdict artifacts (PASS/FAIL)
- Lists issues and suggestions

### Workflow

```
workflow/
├── __init__.py
└── approval.py                  # Approval management
```

**ApprovalWorkflow:** `workflow/approval.py`
- Manages approval requests
- Tracks approved/rejected items
- Provides logging

---

## Documentation Files

### QUICKSTART.md
**Purpose:** Get started in 5 minutes
**Contains:**
- Prerequisites
- Setup steps
- First commands to try
- Troubleshooting
- Key commands reference

### README.md
**Purpose:** Complete user guide
**Contains:**
- Feature overview
- Architecture explanation
- Installation instructions
- Usage guide for all tasks
- Configuration details
- Example workflows
- Error handling
- Limitations
- Future enhancements

### EXAMPLES.md
**Purpose:** Detailed usage examples
**Contains:**
- 12 complete examples with expected output
- Command and output pairs
- Approved and rejected scenarios
- Error scenarios
- Complex workflows
- Tips for best results

### ARCHITECTURE.md
**Purpose:** Technical design details
**Contains:**
- System overview
- Core patterns explanation
- Agent implementations
- Tool layer design
- Data models
- Design decisions
- Extensibility points
- Configuration details
- Error handling strategy

### PATTERNS.md
**Purpose:** Required pattern implementation
**Contains:**
- Planning pattern (with flow diagram)
- Tool use pattern (with examples)
- Reflection pattern (with artifact examples)
- Multi-agent pattern (with roles chart)
- Pattern summary
- All patterns clearly identified and explained

### BUILD_SUMMARY.md
**Purpose:** What was built and why
**Contains:**
- Project overview
- Core implementations
- Agent descriptions
- Tool layer summary
- Data models
- CLI interface reference
- Project structure
- What's included and not included

---

## Commands & CLI

### Entry Point: main.py

**Commands:**
```bash
python main.py review --base main
python main.py review --range HEAD~3..HEAD
python main.py draft issue --instruction "..."
python main.py draft pr --instruction "..." --head branch --base main
python main.py improve issue --number N
python main.py improve pr --number N
```

**Global Options:**
```bash
python main.py -r /path/to/repo [command]
python main.py --verbose [command]
python main.py --help
```

---

## Key Classes

### Agent Classes
- **ReviewerAgent** - Code analysis
- **PlannerAgent** - Decision-making
- **WriterAgent** - Content generation
- **GatekeeperAgent** - Safety & approval
- **CriticAgent** - Reflection/critique

### Tool Classes
- **OllamaLLM** - LLM interface
- **GitTools** - Git wrapper
- **GitHubAPI** - GitHub API wrapper

### Data Classes
- **ChangeSummary** - Review result
- **IssueDraft** - Issue template
- **PRDraft** - PR template
- **ReflectionResult** - Verdict
- **ReviewResult** - Task 1 output
- **DraftResult** - Task 2 output
- **ImprovementResult** - Task 3 output

### Task Classes
- **ReviewTask** - Task 1 orchestration
- **DraftTask** - Task 2 orchestration
- **ImproveTask** - Task 3 orchestration

---

## Pattern Implementation Map

### Planning Pattern
- **Implemented in:** `tasks/review.py`, `tasks/draft.py`
- **Visible in:** Multi-step execution with clear planning phases
- **Example:** Review planning → Analysis → Decision → Reflection → Results

### Tool Use Pattern
- **Implemented in:** `tools/git_tools.py`, `tools/github_tools.py`, `tools/llm.py`
- **Used by:** Reviewer, Writer, tasks
- **Example:** Real git diff, not fabricated

### Reflection Pattern
- **Implemented in:** `reflection/critic.py`
- **Used by:** All agents before major decisions
- **Produces:** ReflectionResult artifact with verdict

### Multi-Agent Pattern
- **Implemented in:** `agents/` directory
- **Roles:** Reviewer, Planner, Writer, Gatekeeper
- **Coordination:** Tasks orchestrate agent collaboration

---

## Development Guide

### Adding a New Task
1. Create `tasks/new_task.py`
2. Implement task class
3. Use agents (Reviewer, Planner, Writer, Gatekeeper)
4. Add CLI subcommand in `main.py`
5. Document in README and EXAMPLES

### Adding a New Agent Role
1. Create `agents/new_role.py`
2. Define responsibility
3. Implement key methods
4. Integrate into tasks
5. Add to agents/__init__.py

### Adding a New Tool
1. Create `tools/new_tool.py`
2. Implement methods
3. Add error handling
4. Update relevant agents
5. Document usage

---

## Testing Considerations

### What's Not Included (As Requested)
- ❌ Unit tests
- ❌ Integration tests
- ❌ E2E tests
- ❌ Test fixtures

### What Could Be Tested
- Each agent independently
- Task orchestration
- Tool operations
- Data models validation
- CLI argument parsing

---

## Configuration & Environment

### Environment Variables
```bash
GITHUB_TOKEN         # GitHub personal access token
GITHUB_OWNER         # Repository owner
GITHUB_REPO          # Repository name
OLLAMA_BASE_URL      # Ollama server (default: http://localhost:11434)
```

### Config File: config.py
```python
LLMConfig            # Model, temperature, timeout
GitHubConfig         # Token, owner, repo
AgentConfig          # All settings combined
```

---

## Statistics

- **Total Python Files:** 15
- **Total Lines of Code:** ~2,500+
- **Total Documentation:** ~2,000+ lines
- **Agent Roles:** 4
- **Tasks:** 3
- **Tools:** 3
- **Data Models:** 10+ classes
- **CLI Commands:** 6 main commands + variations

---

## Quick Reference

### Task 1: Review Changes
**File:** `tasks/review.py`
**Agents Used:** Reviewer, Planner, Critic
**Input:** Git base branch or commit range
**Output:** ReviewResult with analysis

### Task 2: Draft and Create
**File:** `tasks/draft.py`
**Agents Used:** Planner, Writer, Critic, Gatekeeper
**Input:** Natural language instruction
**Output:** DraftResult with created URL (if approved)

### Task 3: Improve Existing
**File:** `tasks/improve.py`
**Agents Used:** Reviewer, Writer, Critic
**Input:** GitHub issue or PR number
**Output:** ImprovementResult with suggestions

---

## Reading Order

For understanding the system:

1. **QUICKSTART.md** - Get it running
2. **README.md** - Understand features
3. **EXAMPLES.md** - See it in action
4. **PATTERNS.md** - How patterns work
5. **ARCHITECTURE.md** - Deep dive
6. **BUILD_SUMMARY.md** - What was built
7. **Source code** - Implementation details

For development:

1. **main.py** - Entry point
2. **agents/** - Agent implementations
3. **tasks/** - Task orchestration
4. **tools/** - External integrations
5. **models/** - Data structures

---

## Support & Troubleshooting

See **QUICKSTART.md** section "Troubleshooting" for common issues.

See **README.md** section "Error Handling" for detailed error information.

See **EXAMPLES.md** section "Troubleshooting" for problem-solution pairs.

---

Generated: 2024-02-26
