# GitHub Agent - Documentation Index

## 📚 Complete Documentation

Start here to navigate all documentation and source code.

---

## 🚀 Quick Start (Read First!)

### [QUICKSTART.md](QUICKSTART.md)
Get running in 5 minutes with:
- Prerequisites (Python, Ollama, ministral-3b)
- Setup steps
- First commands
- Quick troubleshooting

**Best for:** "I just want to try it"

---

## 📖 User Guides

### [README.md](README.md)
Complete feature guide with:
- ✅ What the agent does
- ✅ Installation guide
- ✅ Usage for all 3 tasks
- ✅ Configuration options
- ✅ Example workflows
- ✅ Error handling
- ✅ Limitations and future work

**Best for:** "How do I use this?"

### [EXAMPLES.md](EXAMPLES.md)
12 detailed examples showing:
- ✅ Each task with expected output
- ✅ Approval and rejection flows
- ✅ Error scenarios
- ✅ Complete workflows
- ✅ Tips and troubleshooting

**Best for:** "Show me examples"

---

## 🏗️ Architecture & Design

### [ARCHITECTURE.md](ARCHITECTURE.md)
Technical deep dive covering:
- ✅ System overview and flow diagrams
- ✅ Core patterns explained
- ✅ Agent implementations and responsibilities
- ✅ Tool layer design
- ✅ Data models reference
- ✅ CLI interface details
- ✅ Design decisions
- ✅ Extensibility points
- ✅ Configuration guide

**Best for:** "How does this work?"

### [PATTERNS.md](PATTERNS.md)
Required patterns documentation:
- ✅ **Planning Pattern** - Structured planning steps
- ✅ **Tool Use Pattern** - Real tools, no fabrication
- ✅ **Reflection Pattern** - Critique system with artifacts
- ✅ **Multi-Agent Pattern** - 4 distinct roles

Each pattern is explained with:
- Code implementation
- Usage examples
- Flow diagrams
- Artifact examples

**Best for:** "How are the requirements implemented?"

### [BUILD_SUMMARY.md](BUILD_SUMMARY.md)
High-level overview of:
- ✅ What was built
- ✅ Features implemented
- ✅ Tasks completed
- ✅ Agents and tools
- ✅ Project structure
- ✅ Requirements met
- ✅ Statistics

**Best for:** "What did you build?"

### [MANIFEST.md](MANIFEST.md)
Complete file reference with:
- ✅ File structure map
- ✅ Class reference guide
- ✅ Development guide
- ✅ Quick reference
- ✅ Reading recommendations

**Best for:** "Where is everything?"

---

## 📁 Source Code Structure

```
github_agent/
│
├── 📄 config.py                 → Configuration (LLM, GitHub)
├── 📄 main.py                   → CLI entry point
├── 📄 requirements.txt           → Dependencies (requests)
│
├── 📁 agents/                   → Four agent roles
│   ├── reviewer.py              → Analyzes code
│   ├── planner.py               → Makes decisions
│   ├── writer.py                → Drafts content
│   └── gatekeeper.py            → Approves & verifies
│
├── 📁 tools/                    → Real tool integrations
│   ├── llm.py                   → Ollama + ministral-3b
│   ├── git_tools.py             → Git operations
│   └── github_tools.py          → GitHub API
│
├── 📁 models/                   → Data structures
│   └── schemas.py               → 10+ data classes
│
├── 📁 tasks/                    → Three core tasks
│   ├── review.py                → Task 1: Review changes
│   ├── draft.py                 → Task 2: Draft & create
│   └── improve.py               → Task 3: Improve existing
│
├── 📁 reflection/               → Critique engine
│   └── critic.py                → Verdict artifacts
│
└── 📁 workflow/                 → Approval management
    └── approval.py              → Human approval flow
```

---

## 🎯 Three Core Tasks

### Task 1: Review Changes
**Files:** `tasks/review.py`, `agents/reviewer.py`, `agents/planner.py`

Review code changes and determine recommended action.

```bash
python main.py review --base main
python main.py review --range HEAD~3..HEAD
```

**Output:** ReviewResult with:
- Category, risk level, action
- Issues found with evidence
- Recommendations

### Task 2: Draft and Create
**Files:** `tasks/draft.py`, `agents/writer.py`, `agents/gatekeeper.py`

Draft GitHub issues/PRs with human approval.

```bash
python main.py draft issue --instruction "Add feature X"
python main.py draft pr --instruction "Refactor code"
```

**Output:** DraftResult with:
- Draft (shown to user)
- Approval status
- Created URL (if approved)

### Task 3: Improve Existing
**Files:** `tasks/improve.py`, `agents/writer.py`, `reflection/critic.py`

Analyze and improve existing issues/PRs.

```bash
python main.py improve issue --number 42
python main.py improve pr --number 17
```

**Output:** ImprovementResult with:
- Issues found
- Improvement suggestions
- Improved version

---

## 🤖 Four Agent Roles

### Reviewer Agent
**File:** `agents/reviewer.py`
- Analyzes code changes
- Identifies issues with evidence
- Assesses risk levels
- Categorizes changes

### Planner Agent
**File:** `agents/planner.py`
- Validates scope
- Decides actions
- Sequences operations

### Writer Agent
**File:** `agents/writer.py`
- Drafts issues and PRs
- Structures content
- Improves based on feedback

### Gatekeeper Agent
**File:** `agents/gatekeeper.py`
- Requests human approval (interactive)
- Verifies completeness
- Checks safety
- **Only agent that creates**

---

## 🔧 Technology Stack

### Core
- **Python 3.9+** - Language
- **ArgumentParser** - CLI
- **Dataclasses** - Type-safe models

### AI/LLM
- **Ollama** - Local LLM server
- **ministral-3b** - Code understanding model

### Integration
- **Git** - Version control analysis
- **GitHub API** - Issue/PR management
- **Requests** - HTTP client

---

## 📊 Key Metrics

| Metric | Value |
|--------|-------|
| Python Files | 15 |
| Lines of Code | ~2,500+ |
| Documentation Lines | ~2,000+ |
| Agent Roles | 4 |
| Core Tasks | 3 |
| Tools | 3 |
| Data Models | 10+ |
| Required Patterns | 4 ✅ |

---

## 🎓 Learning Path

### For Users
1. **[QUICKSTART.md](QUICKSTART.md)** - Get it working (5 min)
2. **[README.md](README.md)** - Understand features (15 min)
3. **[EXAMPLES.md](EXAMPLES.md)** - See it in action (20 min)
4. Try the commands yourself!

### For Developers
1. **[ARCHITECTURE.md](ARCHITECTURE.md)** - System design (20 min)
2. **[PATTERNS.md](PATTERNS.md)** - Required patterns (15 min)
3. **[MANIFEST.md](MANIFEST.md)** - File reference (10 min)
4. Read source code in `agents/`, `tasks/`
5. **[BUILD_SUMMARY.md](BUILD_SUMMARY.md)** - What was built (10 min)

### For Extending
1. **[MANIFEST.md](MANIFEST.md)** - Development guide
2. **[ARCHITECTURE.md](ARCHITECTURE.md)** - Extensibility section
3. Follow patterns in existing code
4. Add new agents/tasks based on templates

---

## ✅ Requirements Checklist

### Three Core Tasks
- ✅ Task 1: Review Changes
- ✅ Task 2: Draft and Create Issue or PR
- ✅ Task 3: Improve Existing Issue or PR

### Four Required Patterns
- ✅ Planning Pattern - See [PATTERNS.md](PATTERNS.md#1-planning-pattern--)
- ✅ Tool Use Pattern - See [PATTERNS.md](PATTERNS.md#2-tool-use-pattern--)
- ✅ Reflection Pattern - See [PATTERNS.md](PATTERNS.md#3-reflection-pattern--)
- ✅ Multi-Agent Pattern - See [PATTERNS.md](PATTERNS.md#4-multi-agent-pattern--)

### Agent Roles
- ✅ Reviewer - Code analysis
- ✅ Planner - Decision-making
- ✅ Writer - Content drafting
- ✅ Gatekeeper - Safety & approval

### Other Requirements
- ✅ Uses local ministral-3b (via Ollama)
- ✅ No testing (as requested)
- ✅ Real tools (git, GitHub) - no fabrication
- ✅ Human approval required before creation
- ✅ Reflection produces artifacts (verdict)

---

## 🚦 Command Reference

### Review Task
```bash
# Against base branch
python main.py review --base main
python main.py review --base develop

# Against commit range
python main.py review --range HEAD~3..HEAD
python main.py review --range v1.0..HEAD
```

### Draft Issue
```bash
python main.py draft issue --instruction "Add input validation"
python main.py draft issue --instruction "Fix SQL injection bug"
```

### Draft PR
```bash
python main.py draft pr --instruction "Refactor payment logic"
python main.py draft pr --instruction "..." --head feature/name --base main
```

### Improve Issues/PRs
```bash
python main.py improve issue --number 42
python main.py improve pr --number 17
```

### Global Options
```bash
python main.py -r /path/to/repo [command]
python main.py --verbose [command]
python main.py --help
```

---

## 🔍 Key Concepts

### ChangeSummary
Review analysis result containing:
- Category (feature, bugfix, security, etc.)
- Risk level (low, medium, high, critical)
- Recommended action (issue, PR, none)
- Issues found with evidence
- Recommendations

### IssueDraft
GitHub issue template with:
- Title and description
- Problem statement with evidence
- Acceptance criteria
- Risk level
- Labels

### PRDraft
GitHub PR template with:
- Title and summary
- Files affected
- Behavior changes
- Test plan
- Risk level
- Labels

### ReflectionResult
Verdict artifact from Critic containing:
- Verdict (PASS/FAIL)
- Issues found
- Suggestions for improvement
- Confidence score

---

## ❓ FAQ

**Q: Do I need GitHub credentials?**
A: Only if you want to create issues/PRs. Review and improve work without it.

**Q: What LLM is used?**
A: ministral-3b via local Ollama (privacy-preserving, no API keys needed).

**Q: Can I extend the agent?**
A: Yes! See [MANIFEST.md](MANIFEST.md#development-guide) development guide.

**Q: Is it tested?**
A: No unit/integration/e2e tests (as requested). Functionality tested manually.

**Q: What are the limitations?**
A: See [README.md](README.md#limitations) for complete list.

---

## 📝 Documentation Files Reference

| File | Purpose | Read Time |
|------|---------|-----------|
| [QUICKSTART.md](QUICKSTART.md) | Get started in 5 min | 5 min |
| [README.md](README.md) | Complete user guide | 20 min |
| [EXAMPLES.md](EXAMPLES.md) | Detailed examples | 15 min |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Technical design | 25 min |
| [PATTERNS.md](PATTERNS.md) | Pattern implementation | 20 min |
| [BUILD_SUMMARY.md](BUILD_SUMMARY.md) | What was built | 10 min |
| [MANIFEST.md](MANIFEST.md) | File reference | 15 min |

**Total Documentation:** ~2,000+ lines across 7 comprehensive files

---

## 🎯 Next Steps

1. **Read** [QUICKSTART.md](QUICKSTART.md) to get started
2. **Run** the first command to test it
3. **Explore** [EXAMPLES.md](EXAMPLES.md) for different scenarios
4. **Review** [PATTERNS.md](PATTERNS.md) to understand design
5. **Extend** based on [MANIFEST.md](MANIFEST.md) development guide

---

## 📞 Support

For specific issues, see:
- **Setup problems** → [QUICKSTART.md](QUICKSTART.md) Troubleshooting
- **Usage questions** → [README.md](README.md)
- **Examples needed** → [EXAMPLES.md](EXAMPLES.md)
- **Architecture questions** → [ARCHITECTURE.md](ARCHITECTURE.md)
- **Pattern questions** → [PATTERNS.md](PATTERNS.md)
- **File location** → [MANIFEST.md](MANIFEST.md)

---

## 📄 Index Last Updated

Date: 2024-02-26
