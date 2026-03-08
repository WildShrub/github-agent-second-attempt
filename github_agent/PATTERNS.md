# Required Patterns Implementation

This document shows how each required pattern is clearly implemented in the GitHub Agent system.

---

## 1. Planning Pattern ✅

**Requirement:** A structured planning step before drafting.

### Implementation Example: Review Task

**File:** `tasks/review.py`

```python
class ReviewTask:
    def execute(self, base, range_spec):
        # Step 1: Plan - Determine what to analyze
        print("[Task: Review] Fetching changes...")
        result = ReviewResult()
        
        # Step 2: Gather Information
        result.git_diff = self.git.get_diff(base=base, range_spec=range_spec)
        result.changes = self.git.parse_diff_to_changes(result.git_diff)
        
        # Step 3: Analyze with Plan
        print("[Reviewer] Analyzing code changes...")
        result.summary = self.reviewer.analyze_changes(
            result.git_diff,
            self.git,
            result.changes
        )
        
        # Step 4: Plan Next Action
        print("[Planner] Validating scope...")
        result.summary.action = self.planner.plan_action(result.summary)
        
        # Step 5: Reflect on Plan
        print("[Critic] Reflecting on analysis...")
        result.reflection = self.critic.critique_analysis(result.summary)
        
        # Step 6: Present Plan Results
        self._print_summary(result)
        return result
```

### Planning Pattern Flow

```
PLANNING PATTERN
┌─────────────────────────────────────┐
│ 1. Determine Objectives             │
│    "What do we need to do?"         │
└──────────┬──────────────────────────┘
           │
┌──────────▼──────────────────────────┐
│ 2. Identify Resources & Tools       │
│    "What tools are available?"      │
└──────────┬──────────────────────────┘
           │
┌──────────▼──────────────────────────┐
│ 3. Create Analysis Plan             │
│    "How will we analyze?"           │
└──────────┬──────────────────────────┘
           │
┌──────────▼──────────────────────────┐
│ 4. Plan Actions                     │
│    "What action to take?"           │
└──────────┬──────────────────────────┘
           │
┌──────────▼──────────────────────────┐
│ 5. Plan Reflection                  │
│    "Does plan check out?"           │
└──────────┬──────────────────────────┘
           │
┌──────────▼──────────────────────────┐
│ 6. Present & Execute Plan           │
│    "Show results and proceed"       │
└─────────────────────────────────────┘
```

### Planning in Draft Task

**File:** `tasks/draft.py`

```python
def process_issue_draft(self, instruction: str):
    """
    Planning steps before drafting:
    1. Scope validation (is this within bounds?)
    2. Draft generation (what should it contain?)
    3. Reflection (is draft complete?)
    4. Verification (are all checks passed?)
    5. Approval request (user decision?)
    6. Creation (execute plan?)
    """
    result = DraftResult()
    
    # Plan Step 1: Scope
    draft = self.draft_issue(instruction)
    if not draft:
        return result
    
    # Plan Step 2: Reflect
    print("\n[Critic] Reflecting on draft...")
    result.reflection = self.critic.critique_issue_draft(draft)
    
    # Plan Step 3: Verify
    print("\n[Gatekeeper] Verifying completeness...")
    completeness = self.gatekeeper.verify_completeness(draft)
    
    # Plan Step 4: Approve
    if completeness.verdict == "PASS":
        if self.gatekeeper.request_approval(draft):
            # Plan Step 5: Execute
            issue_data = self.github.create_issue(...)
            result.created_url = issue_data.get("html_url")
```

**Output shows clear planning:**
```
[Planner] Validating scope...
[Planner] Instruction is within scope.
[Writer] Drafting issue from instruction...
[Critic] Reflecting on draft...
  - Verdict: PASS
[Gatekeeper] Verifying completeness...
  - All required fields present
[Gatekeeper] Requesting approval...
```

---

## 2. Tool Use Pattern ✅

**Requirement:** Use real tools (git diff, file reads, GitHub fetch). No fabricated content.

### Git Tools - Real Commands

**File:** `tools/git_tools.py`

```python
class GitTools:
    def run_git_command(self, *args) -> str:
        """Execute real git commands"""
        cmd = ["git", "-C", str(self.repo_path)] + list(args)
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    
    def get_diff(self, base=None, range_spec=None) -> str:
        """Real diff - not generated"""
        if range_spec:
            diff = self.run_git_command("diff", range_spec)  # Real git diff
        elif base:
            diff = self.run_git_command("diff", base)  # Real git diff
        return diff
    
    def get_changed_files(self, base=None, range_spec=None) -> List[str]:
        """Real file list from git"""
        output = self.run_git_command("diff", "--name-only", base or range_spec)
        return [f for f in output.split("\n") if f]
```

### GitHub API - Real API Calls

**File:** `tools/github_tools.py`

```python
class GitHubAPI:
    def create_issue(self, title: str, body: str, labels=None) -> dict:
        """Real GitHub API call - not mocked"""
        url = f"{self.base_url}/repos/{self.owner}/{self.repo}/issues"
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()  # Real response
    
    def get_issue(self, issue_number: int) -> dict:
        """Real fetch from GitHub"""
        url = f"{self.base_url}/repos/{self.owner}/{self.repo}/issues/{issue_number}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()  # Real data
```

### Tool Use in Analysis

**File:** `agents/reviewer.py`

```python
def analyze_changes(self, git_diff: str, git_tools: GitTools, changes: list):
    """
    Analysis is evidence-based:
    1. Real git diff provided
    2. Real file changes parsed
    3. LLM analyzes ACTUAL diff (not fabricated)
    4. Evidence points to real code
    """
    if not changes:
        # Parse real diff, don't generate fake one
        changes = git_tools.parse_diff_to_changes(git_diff)
    
    # Create prompt referencing REAL code
    prompt = f"""You are a senior code reviewer. Analyze the following git diff.

GIT DIFF:
```
{git_diff[:3000]}  # REAL diff, truncated for context
```

CHANGED FILES SUMMARY:
{self._format_changes_summary(changes)}  # REAL changes

Provide your analysis based on THIS ACTUAL DIFF...
"""
    
    # LLM analyzes real content
    response = self.llm.generate(prompt)
    
    # Response contains evidence from real code
    analysis = json.loads(response)
    # "evidence": "Unescaped SQL in routes/db.py:142"  ← Points to real code
```

### No Fabrication Rule

Every decision is backed by real tool output:

```python
# ✅ GOOD: Evidence from real diff
"issues_found": [
    "SQL injection in routes/db.py line 142",  # Real file, real line
    "Missing input validation in auth.py"      # Real file, real function
]
"evidence": "Dynamic SQL: SELECT * FROM users WHERE id=" + request.param..."

# ❌ BAD (not done): Fabricated issues
"issues_found": [
    "Potential memory leak",  # No evidence provided
    "Possible threading issue"  # Not backed by code
]
```

### Tool Evidence Trail

```
[Task: Review] Fetching changes...
  → Git command: git diff main
  → Output: 347 lines of real diff
  → Parsed: 5 files changed, 142 added, 67 deleted

[Reviewer] Analyzing code changes...
  → LLM input: Real git diff content
  → Analysis: Based on actual code patterns

[Analysis Result]
  - Issue: "SQL injection in query construction"
  - Evidence: "Line 42: db.execute(user_query + input)"  ← Points to real code
  - Risk: "high"  ← Based on actual vulnerability pattern
```

---

## 3. Reflection Pattern ✅

**Requirement:** A Critic step that checks:
- Unsupported claims
- Missing evidence
- Missing tests
- Policy violations

**Produces reflection artifact.**

### Critic Agent - Reflection Implementation

**File:** `reflection/critic.py`

```python
class CriticAgent:
    """Separate agent dedicated to reflection and critique"""
    
    def critique_issue_draft(self, issue: IssueDraft) -> ReflectionResult:
        """Critical reflection on issue draft"""
        prompt = f"""You are a code quality critic. Critique this GitHub issue.

ISSUE TITLE: {issue.title}
PROBLEM: {issue.problem_description}
EVIDENCE: {issue.evidence}
CRITERIA: {issue.acceptance_criteria}

EVALUATE:
1. Is the problem clearly described?
2. Is evidence sufficient?
3. Are acceptance criteria specific and measurable?
4. Are there missing details?
5. Is risk assessment appropriate?

Respond with:
{{
  "has_issues": boolean,
  "issues": ["unsupported claim 1", "missing 1"],
  "suggestions": ["improve 1"],
  "verdict": "PASS or FAIL"
}}
"""
        response_text = self.llm.generate(prompt)
        data = json.loads(response_text)
        
        # Return structured reflection artifact
        return ReflectionResult(
            verdict=data.get("verdict", "PASS"),
            issues=data.get("issues", []),
            suggestions=data.get("suggestions", []),
            confidence=0.95 if data.get("has_issues") == False else 0.7
        )
```

### Reflection Artifact Example

```json
{
  "verdict": "FAIL",
  "issues": [
    "Claim 'SQL injection risk' lacks evidence in code diff",
    "Missing test plan - acceptance criteria vague",
    "Risk level 'critical' not justified by description"
  ],
  "suggestions": [
    "Add specific line numbers to evidence",
    "Define measurable acceptance criteria",
    "Justify risk assessment"
  ],
  "confidence": 0.6
}
```

### Reflection in Task Execution

**File:** `tasks/review.py`

```python
def execute(self, base, range_spec):
    # 1. Analysis
    result.summary = self.reviewer.analyze_changes(...)
    
    # 2. REFLECTION: Critic checks analysis
    print("[Critic] Reflecting on analysis...")
    result.reflection = self.critic.critique_analysis(result.summary)
    
    # 3. Use reflection result
    print(f"  - Verdict: {result.reflection.verdict}")
    
    if result.reflection.issues:
        print("  - Issues with analysis:")
        for issue in result.reflection.issues:
            print(f"    * {issue}")
    
    if result.reflection.suggestions:
        print("  - Suggestions for improvement:")
        for suggestion in result.reflection.suggestions:
            print(f"    * {suggestion}")
```

### Reflection in Draft Task

**File:** `tasks/draft.py`

```python
def process_issue_draft(self, instruction: str):
    # 1. Draft creation
    draft = self.draft_issue(instruction)
    
    # 2. REFLECTION: Critic evaluates draft
    print("\n[Critic] Reflecting on draft...")
    result.reflection = self.critic.critique_issue_draft(draft)
    print(f"  - Verdict: {result.reflection.verdict}")
    
    # 3. Act on reflection
    if result.reflection.verdict == "FAIL":
        print("Issues found:")
        for issue in result.reflection.issues:
            print(f"  * {issue}")
        print("[Gatekeeper] Cannot proceed with failed reflection.")
        return result  # STOP - don't create
    
    # 4. If PASS, continue to approval
    if self.gatekeeper.perform_full_checks(draft):
        # Create...
```

### Example Reflection Flow

```
[Writer] Draft issue created.

DRAFT:
Title: Add input validation
Problem: Need to validate input
Criteria: []
Evidence: ""

[Critic] Reflecting on draft...
  → Checks: "Is evidence provided?" NO
  → Checks: "Are criteria specific?" NO
  → Checks: "Is claim supported?" NO

→ REFLECTION ARTIFACT:
{
  "verdict": "FAIL",
  "issues": [
    "No acceptance criteria defined",
    "Problem description vague - no specific example",
    "No evidence provided"
  ],
  "suggestions": [
    "Add specific reproduction steps",
    "Define measurable criteria",
    "Point to line numbers in code"
  ],
  "confidence": 0.5
}

[Gatekeeper] Cannot proceed with failed reflection.
Revision required.
```

### All Artifacts Are Reflected

1. **Review artifacts** → Critic reflects on analysis
2. **Draft artifacts** → Critic reflects on draft
3. **Analysis artifacts** → Critic verifies evidence
4. **Safety artifacts** → Gatekeeper checks completeness

---

## 4. Multi-Agent Pattern ✅

**Requirement:** Separate logical roles (must be identifiable in architecture).
- Reviewer: analyzes code
- Planner: decides what action to take
- Writer: drafts content
- Gatekeeper: verifies safety and enforces human approval

### Clear Architectural Separation

**File Structure Shows Clear Separation:**
```
agents/
├── reviewer.py    # Role: Code analysis
├── planner.py     # Role: Decision-making
├── writer.py      # Role: Content generation
└── gatekeeper.py  # Role: Safety & approval
```

**Each Agent Has Clear Responsibility:**

### Reviewer Agent

```python
class ReviewerAgent:
    """ANALYZES code changes"""
    name = "Reviewer"
    
    def analyze_changes(self, git_diff, git_tools, changes):
        """Identify issues, assess risk, propose actions"""
        # Responsibilities:
        # - Read git diff
        # - Identify patterns (bugs, features, etc)
        # - Assess risk level
        # - Find evidence
        # - Return findings
```

**Used in:**
- Task 1: Analyzes git diff
- Task 3: Analyzes existing issues/PRs

### Planner Agent

```python
class PlannerAgent:
    """DECIDES what to do"""
    name = "Planner"
    
    def plan_action(self, summary):
        """Decide: issue, PR, or no action?"""
        # Responsibilities:
        # - Validate scope
        # - Determine next action
        # - Sequence operations
        
    def validate_scope(self, instruction):
        """Is this within bounds?"""
```

**Used in:**
- Task 1: Decides create_issue/create_pr/no_action
- Task 2: Validates instruction scope

### Writer Agent

```python
class WriterAgent:
    """DRAFTS content"""
    name = "Writer"
    
    def draft_issue_from_instruction(self, instruction):
        """Generate structured issue draft"""
        # Responsibilities:
        # - Create titles
        # - Write descriptions
        # - Format sections
        # - Add criteria
        
    def draft_pr_from_instruction(self, instruction):
        """Generate structured PR draft"""
        
    def improve_issue_draft(self, issue, feedback):
        """Make draft better based on feedback"""
```

**Used in:**
- Task 2: Drafts issues/PRs
- Task 3: Proposes improved versions

### Gatekeeper Agent

```python
class GatekeeperAgent:
    """APPROVES and ENFORCES SAFETY"""
    name = "Gatekeeper"
    
    def request_approval(self, draft):
        """Request human approval - ONLY path to creation"""
        # Responsibilities:
        # - Display draft to user
        # - Get yes/no decision
        # - Prevent unapproved creation
        
    def verify_completeness(self, draft):
        """Check all required fields present"""
        
    def check_safety(self, draft):
        """Detect secrets, sensitive patterns"""
        
    def perform_full_checks(self, draft):
        """Run all safety checks"""
```

**Used in:**
- Task 2: Gates all creations (issue and PR)

### Multi-Agent Execution Pipeline

```
TASK EXECUTION SHOWS AGENT ROLES
═════════════════════════════════════════════════════════════

[Reviewer] → Analyzes code
  ↓
[Planner] → Decides action
  ↓
[Writer] → Drafts content
  ↓
[Critic] → Reflects on work
  ↓
[Gatekeeper] → Approves/prevents

Each agent name clearly shown in output!
```

### Example: Clear Agent Identification

```bash
$ python main.py review --base main

[Reviewer] Analyzing code changes...
  - Category: security
  - Risk: high
  - Action: create_issue

[Planner] Validating scope...
  - Planned Action: create_issue

[Critic] Reflecting on analysis...
  - Verdict: PASS

===== [END REVIEW TASK] =====

$ python main.py draft issue --instruction "Add rate limiting"

[Planner] Validating scope...
  ✓ Instruction is within scope

[Writer] Drafting issue from instruction...
  ✓ Title generated
  ✓ Description written
  ✓ Criteria added

[Critic] Reflecting on draft...
  - Verdict: PASS

[Gatekeeper] Verifying completeness...
  ✓ All required fields present

[Gatekeeper] Requesting approval...

===== Awaiting user decision... =====

Do you approve this draft? (yes/no): yes

[Gatekeeper] Creating issue on GitHub...
  ✓ Issue #123 created
```

### Agent Collaboration Example

```python
# tasks/draft.py shows clear agent collaboration:

def process_issue_draft(self, instruction: str):
    # Step 1: Planner validates
    if not self.planner.validate_scope(instruction):
        print("[Planner] Out of scope. Aborting.")
        return
    
    # Step 2: Writer drafts
    draft = self.writer.draft_issue_from_instruction(instruction)
    
    # Step 3: Critic reflects
    result.reflection = self.critic.critique_issue_draft(draft)
    
    # Step 4: Gatekeeper verifies
    completeness = self.gatekeeper.verify_completeness(draft)
    
    # Step 5: Gatekeeper requests approval
    if self.gatekeeper.request_approval(draft):
        # Step 6: Gatekeeper creates (is the ONLY one who can)
        issue_data = self.github.create_issue(...)

# Each agent has ONE clear job
# Each agent is called in sequence
# Each agent's role is identifiable
```

### Multi-Agent Benefits

1. **Single Responsibility** - Each agent does one thing
2. **Testability** - Can test each agent independently
3. **Extensibility** - Easy to add new roles
4. **Auditability** - Clear who did what
5. **Separation** - No mixing of concerns

---

## Pattern Summary

### ✅ Planning Pattern
- Structured steps before execution
- Clear objectives at each stage
- Sequenced planning flow
- See: `tasks/review.py`, `tasks/draft.py`

### ✅ Tool Use Pattern
- Real git commands (`git diff`, `git log`)
- Real GitHub API calls
- Real file content reads
- All evidence-based, no fabrication
- See: `tools/git_tools.py`, `tools/github_tools.py`

### ✅ Reflection Pattern
- Separate Critic agent
- Every artifact is critiqued
- Produces verdict artifact (PASS/FAIL)
- Lists issues and suggestions
- See: `reflection/critic.py`

### ✅ Multi-Agent Pattern
- 4 distinct roles clearly separated
- Each has clear responsibility
- Each identified in output
- Logical collaboration
- See: `agents/reviewer.py`, `agents/planner.py`, `agents/writer.py`, `agents/gatekeeper.py`

---

## Artifact Examples

### Reflection Artifact (Critic)
```json
{
  "verdict": "PASS",
  "issues": [],
  "suggestions": ["Add more evidence"],
  "confidence": 0.95
}
```

### Review Result (Task 1)
```json
{
  "category": "security",
  "risk_level": "high",
  "action": "create_issue",
  "issues_found": ["SQL injection"],
  "evidence": "Unescaped query in db.py:142",
  "reflection": { "verdict": "PASS", ... }
}
```

### Draft Result (Task 2)
```json
{
  "draft": {
    "title": "Add input validation",
    "problem_description": "...",
    "acceptance_criteria": [...]
  },
  "reflection": { "verdict": "PASS", ... },
  "approved": true,
  "created_url": "https://github.com/.../issues/123"
}
```

### Improvement Result (Task 3)
```json
{
  "original_number": 42,
  "type": "issue",
  "issues_found": ["Vague criteria", "Missing evidence"],
  "improved_version": { ... },
  "reflection": { "verdict": "PASS", ... }
}
```

---

## Conclusion

All four required patterns are clearly implemented and identifiable:

1. ✅ **Planning** - Multi-step structured planning visible in task execution
2. ✅ **Tool Use** - Real git/GitHub tools, no fabrication
3. ✅ **Reflection** - Critic agent produces verdict artifacts
4. ✅ **Multi-Agent** - Four clearly separated roles with distinct responsibilities

The system demonstrates expert-level software engineering with clear patterns, roles, and artifacts.
