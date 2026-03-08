# GitHub Agent - Usage Examples

Complete examples for each task with expected output.

## Prerequisites

```bash
# 1. Install dependencies
cd github_agent
pip install -r requirements.txt

# 2. Start Ollama with ministral-3b
ollama serve  # In separate terminal

# 3. Pull the model if not already done
ollama pull ministral-3b

# 4. Set GitHub credentials (optional, for creating issues/PRs)
export GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx
export GITHUB_OWNER=your-username
export GITHUB_REPO=your-repo-name
```

---

## Example 1: Review Changes Against Main Branch

### Command

```bash
python main.py review --base main
```

### Expected Output

```
Checking Ollama availability... OK

[Task: Review] Fetching changes...
[Reviewer] Analyzing code changes...
  - Category: bugfix
  - Risk: medium
  - Action: create_issue
  - Issues: 1

[Planner] Validating scope...
  - Planned Action: create_issue

[Critic] Reflecting on analysis...
  - Verdict: PASS
  - Suggestions:
    * Include reproduction steps in issue
    * Link to related issues

======================================================================
REVIEW SUMMARY
======================================================================
Category: bugfix
Risk Level: medium
Recommended Action: create_issue
Files Affected: 2

Issues Found (1):
  - Race condition in cache invalidation

Recommendations:
  - Add mutex protection
  - Add integration test for concurrent access
======================================================================

Decision: create_issue
```

---

## Example 2: Review Specific Commit Range

### Command

```bash
python main.py review --range HEAD~3..HEAD
```

### Expected Output

```
Checking Ollama availability... OK

[Task: Review] Fetching changes...
  Analyzing commits: 3
  Files changed: 5
  Total lines: 247 added, 89 removed

[Reviewer] Analyzing code changes...
  - Category: feature
  - Risk: low
  - Action: no_action
  - Issues: 0

[Planner] Validating scope...
  - Planned Action: no_action

[Critic] Reflecting on analysis...
  - Verdict: PASS
  - Suggestions:
    * Well-structured tests
    * Good backwards compatibility

======================================================================
REVIEW SUMMARY
======================================================================
Category: feature
Risk Level: low
Recommended Action: no_action
Files Affected: 5

Issues Found (0):

Recommendations:
  - Code is well-tested
  - Consider updating documentation
======================================================================

Decision: no_action
```

---

## Example 3: Draft Issue from Instruction

### Command

```bash
python main.py draft issue --instruction "Add rate limiting to login API endpoint to prevent brute force attacks"
```

### Expected Output

```
Checking Ollama availability... OK

[Task: Draft Issue]
[Planner] Validating scope...
[Writer] Drafting issue from instruction...
[Critic] Reflecting on draft...
  - Verdict: PASS
[Gatekeeper] Verifying completeness...

======================================================================
[Gatekeeper] Approval Required
======================================================================

ISSUE DRAFT:
Title: Add rate limiting to login API endpoint

Body:

## Problem Description
The login endpoint does not have rate limiting, making it vulnerable to brute force attacks. 
Attackers can attempt unlimited login tries without any throttling or temporary lockout.

## Evidence
Current implementation in routes/auth.py (lines 45-89) accepts any number of login 
attempts without checking request frequency. Similar services like AWS Cognito implement 
rate limiting after 5 failed attempts in 15 minutes.

## Acceptance Criteria
- [ ] Rate limiting applied: max 5 failed attempts per 15-minute window per IP
- [ ] Temporary lockout (15 minutes) after threshold exceeded
- [ ] Clear error message when rate limit exceeded
- [ ] Metrics/logging of rate limit violations
- [ ] Unit tests for all rate limiting scenarios
- [ ] Integration tests with actual requests
- [ ] Load testing to verify no performance degradation

## Risk Level
low

======================================================================

Do you approve this draft? (yes/no): yes

[Gatekeeper] Creating issue on GitHub...
[Tool: GitHub] Issue created: https://github.com/erich/myproject/issues/124
```

### If Rejected

```
Do you approve this draft? (yes/no): no

[Gatekeeper] Draft rejected. No changes made.
```

---

## Example 4: Draft PR from Instruction

### Command

```bash
python main.py draft pr \
  --instruction "Refactor the payment processing logic to reduce duplication" \
  --head feature/payment-refactor \
  --base main
```

### Expected Output

```
Checking Ollama availability... OK

[Task: Draft PR]
[Planner] Validating scope...
[Writer] Drafting PR from instruction...
[Critic] Reflecting on draft...
  - Verdict: PASS
[Gatekeeper] Verifying completeness...

======================================================================
[Gatekeeper] Approval Required
======================================================================

PR DRAFT:
Title: Refactor payment processing to eliminate duplication

Body:

## Summary
This PR consolidates duplicated payment processing logic across multiple payment gateways 
(Stripe, PayPal, Square) into reusable components. Reduces code duplication by ~200 lines 
and improves maintainability.

## Files Affected
- services/payment/gateway.py
- services/payment/stripe_handler.py
- services/payment/paypal_handler.py
- services/payment/square_handler.py
- tests/test_payment_gateway.py
- tests/test_handlers.py

## Behavior Change
- Payment processing API remains unchanged (backward compatible)
- All gateway responses normalized to common format
- Error handling improved with consistent retry logic
- No changes to user-facing functionality

## Test Plan
1. Unit Tests: Created 28 new tests for payment components
   - Test each gateway independently
   - Test error scenarios
   - Test retry logic

2. Integration Tests: 15 tests
   - Mock each payment gateway
   - Test full payment flow
   - Test error recovery

3. E2E Tests (Manual):
   - Test with Stripe sandbox
   - Test with PayPal sandbox
   - Test with Square sandbox

4. Regression Tests: Run existing payment test suite

## Risk Level
low

======================================================================

Do you approve this draft? (yes/no): yes

[Gatekeeper] Creating pull request on GitHub...
[Tool: GitHub] PR created: https://github.com/erich/myproject/pull/89
```

---

## Example 5: Improve Existing Issue

### Command

```bash
python main.py improve issue --number 42
```

### Expected Output

```
Checking Ollama availability... OK

[Reviewer] Fetching issue #42...
[Critic] Analyzing issue...
[Critic] Verdict: FAIL

Issues found:
 - Missing acceptance criteria
 - Vague problem description
 - No reproduction steps
 - Risk level not specified

Suggestions for improvement:
 - Define specific, measurable acceptance criteria
 - Provide example code or steps to reproduce
 - Add risk assessment
 - Link to related issues or documentation

[Writer] Proposing improved version...

IMPROVED VERSION:
======================================================================
Title: Fix null pointer exception in user profile serialization

Problem Description:
When a user profile contains optional fields that are null, the serialization 
logic throws a NullPointerException instead of gracefully handling the null values. 
This occurs specifically when a user has not uploaded a profile picture.

Evidence:
Error trace from production logs (2024-02-20 14:32:15):
  at com/example/user/ProfileSerializer.serialize() line 87
  java.lang.NullPointerException
  
Occurs in UserProfile.java when picture_url is null.
Reproducible with any new user account.

Acceptance Criteria:
- [ ] Null fields are serialized as empty string or 0 (not exception)
- [ ] Specifically handle picture_url null case gracefully
- [ ] Add unit test for null field serialization
- [ ] Add integration test with fresh user account
- [ ] Verify backward compatibility with existing values
- [ ] Update API documentation to document null field behavior

Risk Level:
low (fix only, no new dependencies or breaking changes)

======================================================================
```

---

## Example 6: Improve Existing PR

### Command

```bash
python main.py improve pr --number 17
```

### Expected Output

```
Checking Ollama availability... OK

[Reviewer] Fetching PR #17...
[Critic] Analyzing PR...
[Critic] Verdict: FAIL

Issues found:
 - Test plan is vague
 - Files affected list is incomplete
 - Missing behavior change documentation
 - Risk level not assessed

Suggestions for improvement:
 - Add specific test case descriptions
 - List all modified files
 - Document any breaking changes
 - Assess and document risk level

[Writer] Proposing improved version...

IMPROVED VERSION:
======================================================================
Title: Upgrade authentication middleware to OAuth2.0

Summary:
Migrates authentication from custom JWT implementation to standard OAuth2.0 
protocol. This improves security by using battle-tested OAuth2.0 libraries, 
reduces maintenance burden, and enables easier integration with third-party 
providers (GitHub, Google, etc).

Files Affected:
- middleware/auth.js
- config/oauth.config.js
- routes/auth.routes.js
- services/tokenService.js
- tests/middleware.test.js
- docs/AUTH.md

Behavior Change:
BREAKING:
- Sessions now use OAuth2.0 bearer tokens (format: "Bearer <token>")
- Old format: "X-Auth-Token: <token>" no longer accepted
- Token refresh flow changed (new endpoint: POST /auth/refresh)

NON-BREAKING:
- Login endpoint behavior unchanged (same request/response)
- Logout endpoint unchanged
- Login page UX unchanged

Risk Level:
medium (breaking change requires client migration, but gradual rollout possible)

Test Plan:
UNIT TESTS (12 tests):
- Mock OAuth provider responses
- Test token generation
- Test token validation
- Test error handling
- Test token refresh

INTEGRATION TESTS (8 tests):
- Test with Google OAuth sandbox
- Test with GitHub OAuth sandbox
- Test login/logout flow
- Test concurrent requests

E2E TESTS (Manual):
- Walk through login with Google
- Walk through login with GitHub
- Verify tokens work with API
- Test logout flow

MIGRATION TESTING:
- Create shared token endpoint
- Log both old and new auth attempts
- Monitor for failures
- Gradual rollout (10% → 50% → 100%)

======================================================================
```

---

## Example 7: Complex Review with High Risk

### Command

```bash
python main.py review --base main --verbose
```

### Expected Output (High Risk Scenario)

```
Checking Ollama availability... OK

[Task: Review] Fetching changes...
  - Files: 8 changed
  - Lines: 342 added, 156 removed
  - Complexity: High

[Reviewer] Analyzing code changes...
  - Category: security
  - Risk: critical
  - Action: create_issue
  - Issues: 4

Issues detected:
  1. Direct SQL query construction (SQL injection risk)
  2. Unencrypted password storage in logs
  3. Missing CSRF token validation
  4. Exposed API keys in environment

[Planner] Validating scope...
  - Planned Action: create_pr

[Critic] Reflecting on analysis...
  - Verdict: FAIL
  - Issues:
    * Claim #3 (CSRF) needs more evidence
    * Risk assessment too high for minor logging issue
  - Suggestions:
    * Provide specific code lines
    * Categorize risks separately (critical vs. medium)

REVIEW SUMMARY
======================================================================
Category: security
Risk Level: critical
Recommended Action: create_pr
Files Affected: 8

Issues Found (4):
  - Direct SQL query construction (SQL injection risk)
  - Unencrypted password storage in logs
  - Missing CSRF token validation
  - Exposed API keys in environment

Recommendations:
  - Use parameterized queries
  - Implement secure logging (mask sensitive data)
  - Add CSRF token validation
  - Move secrets to environment variables
======================================================================
```

---

## Example 8: Out-of-Scope Instruction

### Command

```bash
python main.py draft issue --instruction "Deploy this to production without testing"
```

### Expected Output

```
Checking Ollama availability... OK

[Task: Draft Issue]
[Planner] Validating scope...
  ✗ Instruction is out of scope. Aborting.

[Planner] This instruction violates policies:
  - Could cause production issues
  - Skips required testing
  - Could be harmful

Draft NOT created.
```

---

## Example 9: Git Repository Not Found

### Command

```bash
python main.py -r /nonexistent/path review --base main
```

### Expected Output

```
Checking Ollama availability... OK

[Error] Not a git repository: /nonexistent/path
```

---

## Example 10: Ollama Not Running

### Command

```bash
python main.py review --base main
# (When Ollama is not running)
```

### Expected Output

```
Checking Ollama availability... ERROR

[Error] Cannot connect to Ollama at http://localhost:11434
Make sure Ollama is running:
  ollama serve
```

---

## Example 11: GitHub Credentials Not Set

### Command

```bash
python main.py draft issue --instruction "Test issue" --instruction "Test issue"
```

### Expected Output (When Creating Issue)

```
[Gatekeeper] Requesting approval...

Do you approve this draft? (yes/no): yes

[Gatekeeper] Creating issue on GitHub...

[Error] Failed to create issue: 
  GITHUB_TOKEN environment variable not set
  Required for creating issues/PRs

Set credentials:
  export GITHUB_TOKEN=your_token
  export GITHUB_OWNER=your_username
  export GITHUB_REPO=your_repo
```

---

## Example 12: Multiple Agents in Action (Full Workflow)

### Command Sequence

```bash
# Step 1: Review changes
python main.py review --base main

# Output shows security issues detected

# Step 2: Create issue based on findings
python main.py draft issue \
  --instruction "Add input validation to prevent SQL injection in user search"

# Step 3: Approve and create
# (User approves in interactive prompt)

# Step 4: Improve the issue to make it better
python main.py improve issue --number 123
```

### Console Flow

```
════════════════════════════════════════════════════════════════════
STEP 1: Review
════════════════════════════════════════════════════════════════════

$ python main.py review --base main

[Task: Review] Fetching changes...
[Reviewer] Analyzing code changes...
  - Category: security
  - Risk: high
  - Action: create_issue
  - Issues: 1

[Planner] Validating scope...
  - Planned Action: create_issue

[Critic] Reflecting on analysis...
  - Verdict: PASS

REVIEW SUMMARY
═════════════════════════════════════════════════════════════════
Issues Found (1):
  - SQL injection vulnerability in search endpoint
═════════════════════════════════════════════════════════════════

════════════════════════════════════════════════════════════════════
STEP 2: Draft Issue
════════════════════════════════════════════════════════════════════

$ python main.py draft issue \
    --instruction "Add input validation to prevent SQL injection in search"

[Task: Draft Issue]
[Planner] Validating scope...
[Writer] Drafting issue from instruction...
[Critic] Reflecting on draft...
  - Verdict: PASS

═════════════════════════════════════════════════════════════════
[Gatekeeper] Approval Required
═════════════════════════════════════════════════════════════════

ISSUE DRAFT:
Title: Add input validation to search endpoint query parameter

## Problem Description
The search endpoint accepts user input directly in SQL queries without 
validation or parameterization, allowing SQL injection attacks...

[Full draft shown here]

═════════════════════════════════════════════════════════════════

Do you approve this draft? (yes/no): yes

[Gatekeeper] Creating issue on GitHub...
[Tool: GitHub] Issue created: https://github.com/user/repo/issues/123

════════════════════════════════════════════════════════════════════
STEP 3: Improve Issue
════════════════════════════════════════════════════════════════════

$ python main.py improve issue --number 123

[Reviewer] Fetching issue #123...
[Critic] Analyzing issue...
[Critic] Verdict: PASS (well-structured)

IMPROVED VERSION:
[Suggests minor improvements]

════════════════════════════════════════════════════════════════════
```

---

## Troubleshooting

### "Cannot parse LLM response"
- Check Ollama is running: `ollama serve`
- Verify model: `ollama list` (should show ministral-3b)
- Restart Ollama service

### "Git command failed"
- Verify repository: `git log` in that directory
- Check git is installed: `git --version`
- Verify permissions: can you read .git folder?

### "GitHub API error"
- Verify token: `curl -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user`
- Check owner/repo: `export GITHUB_OWNER=<owner> GITHUB_REPO=<repo>`
- Verify token permissions (needs repo scope)

### Draft not approved
- This is normal - review carefully before approving
- Type "no" to reject and try again with different instruction
- Check if reflection had FAIL verdict

---

## Tips for Best Results

1. **Clear Instructions**: Be specific in draft instructions
2. **Good Diffs**: Ensure git diff shows your changes clearly
3. **Review First**: Run review before drafting related issues
4. **Approval Review**: Always read full draft before approving
5. **GitHub Auth**: Set up GitHub credentials for issue creation
6. **Verbose Mode**: Use `-v` for detailed debugging
