# Design Decisions

## Lender Requirements Prioritized

We modeled the following criteria from typical equipment finance lender guidelines:

1. **Credit Scores**
   - FICO minimum/range (personal guarantor)
   - PayNet score (business credit)
   - Credit flags: bankruptcy, tax lien, judgment

2. **Business Profile**
   - Minimum years in business
   - Minimum annual revenue
   - Industry inclusions/exclusions

3. **Loan Parameters**
   - Min/max loan amount
   - Min/max term (months)

4. **Equipment**
   - Equipment type (allowed/excluded)
   - Maximum equipment age

5. **Geographic**
   - State restrictions (allowed/excluded)

## Simplifications Made

1. **PDF Parsing: Text Extraction Only**
   - `app/parsers/pdf_parser.py` extracts text from lender guideline PDFs (using pdfplumber) and returns `raw_text` and per-page `pages`. This supports the workflow for adding new lenders from PDFs.
   - **Mapping from PDF text → policy criteria** is not automated: a human (or future LLM/template) uses the extracted text to build a `LenderPolicyCreate` payload, then creates the lender via the API. The schema and API are ready for that.
   - `source_document` on `LenderPolicy` stores PDF path/URL for traceability.

2. **Hatchet Omitted**
   - Workflow orchestration can be added later. The matching engine is structured for parallelization:
     - `run_matching` iterates over policies sequentially; could be parallelized per lender.
   - Retry logic can wrap `evaluate_application_against_policy`.

3. **Single Policy per Lender**
   - Each lender has one active policy in the seed. The schema supports multiple policies per lender; UI shows the first.

4. **Synchronous Matching**
   - Matching runs synchronously. For scale, this would move to a background job (e.g., Hatchet, Celery).

## Extensibility

### Adding New Policy Checks

1. Create a class in `app/matching/checks/` inheriting `BasePolicyCheck`.
2. Implement `evaluate(context, config, display_name, failure_template)`.
3. Register in `app/matching/checks/__init__.py` CHECK_REGISTRY.

### Adding New Lenders

1. **Via API:** `POST /api/v1/lenders` with policy and criteria (or create lender then `POST .../policies`).
2. **Via seed:** Add to `scripts/seed_lenders.py` and run `python -m scripts.seed_lenders`.
3. **From PDF:** Run `parse_lender_guideline_pdf(pdf_path)` to get raw text; map that to `LenderPolicyCreate` (manually or future tooling); then create lender via API. See [REQUIREMENTS_IMPLEMENTATION.md](REQUIREMENTS_IMPLEMENTATION.md) for the full workflow.

### Editing Existing Policies

- **Lender:** `PATCH /api/v1/lenders/:id` for name, description, is_active.
- **Policies:** `POST /api/v1/lenders/:id/policies` to add; `PATCH`/`DELETE` `.../policies/{policy_id}` to update or remove.
- **Criteria:** `POST`/`PATCH`/`DELETE` `.../policies/{policy_id}/criteria` and `.../criteria/{criterion_id}`.
- **Programs:** `POST`/`PATCH`/`DELETE` `.../policies/{policy_id}/programs` and `.../programs/{program_id}`.

## What We Would Add With More Time

1. **PDF → Policy Auto-Mapping**
   - Text extraction is implemented (`parse_lender_guideline_pdf`). Add templates or LLM step to map extracted text to `PolicyCriterion` with `criterion_type` and `config`; then create lender via existing API.

2. **Hatchet Integration**
   - Workflow: validate → derive features → match (parallel by lender) → persist.
   - Retry on transient failures.
   - Status polling for long-running matches.

3. **Policy Versioning**
   - Full CRUD for criteria and programs is implemented. Add version history and diff view for policies.

4. **Application Validation**
   - Pre-submit validation for completeness.
   - Derive equipment age from description if not provided.

5. **Testing**
   - Unit tests for each policy check.
   - Integration tests for matching engine.
   - E2E tests for critical flows.
