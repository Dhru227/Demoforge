# Specforge Showcase: QuickPay-BBPS Integration

Follow these steps in order using the Cursor Composer (Cmd+I) or Chat (Cmd+L). 
Ensure the Specforge FastAPI server is running.

---

## Phase 1: Context Discovery
**Goal:** Prove the AI knows the specs better than a human.

**Prompt 1:**
> "@specforge List all indexed BBPS spec versions. Specifically, look for 'UPMS' and 'Electricity' modules in v1.0 and v2.0. Summarize the key architectural differences between them."

**Success Criteria:** AI identifies v1.0 (Current) and v2.0 (Draft) and notes that v2.0 introduces asynchronous callback headers.

---

## Phase 2: Requirements Analysis
**Goal:** Map business logic to technical specs.

**Prompt 2:**
> "Read `docs/onboarding_brief.md` and `config/biller_profile.json`. Based on QuickPay's requirement for 'Fetch-then-Pay' in the Electricity category, search the v1.0 specs. List the exact mandatory fields required for a `BillFetch` request."

**Success Criteria:** AI returns a list including `billerId`, `customerParams`, and `agentId`, citing the specific section of the spec.

---

## Phase 3: Agentic Code Generation
**Goal:** Generate spec-compliant code into the local filesystem.

**Prompt 3:**
> "Using the v1.0 schema we just discussed, generate a Python class `QuickPayFetchClient` that implements the BillFetch request. Use the parameters from `biller_profile.json`. Save this file to `workspace/fetch_client.py`. Use `httpx` for the implementation."

**Success Criteria:** 1. `workspace/fetch_client.py` is created.
2. A `.bak` file is created if it already existed (Safety Check).
3. The code contains the correct `billerId` from the JSON config.

---

## Phase 4: The "Hardening" (Error Mapping)
**Goal:** Automate the most tedious part of integration—error handling.

**Prompt 4:**
> "Search the v1.0 specs for all error codes related to 'Biller Down' or 'Validation Failed'. Generate an `error_handler.py` in `workspace/` that maps these BBPS codes to human-readable strings and suggests a 'retry' or 'abort' strategy for each."

**Success Criteria:** AI creates a dictionary mapping codes like `BFR001` to "Technical Error" with a retry logic.

---

## Phase 5: Verification
**Prompt 5:**
> "Review everything in `workspace/`. Compare it against the manual implementation in `reference/manual_client.py`. Create a `SUMMARY.md` in `workspace/` highlighting what the AI-generated version covers that the manual one missed."