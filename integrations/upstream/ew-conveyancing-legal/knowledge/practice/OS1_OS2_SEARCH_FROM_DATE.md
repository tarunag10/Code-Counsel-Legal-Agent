# OS1 and OS2: source date, coverage and priority controls

**Jurisdiction:** England and Wales. **Checked:** 9 December 2026. **Authority:** Land Registration Rules 2003, rules 131 and 147–149; HM Land Registry Practice Guide 12, sections 3.4.1, 3.4.2, 4, and 5.2; current HMLR OS1 and OS2 guidance.

## What to enter as the search-from date

For an **existing registered title** use the date displayed on the official copy of the **individual register** as the date the entries were **subsisting**, or the corresponding subsisting-entries date shown by a qualifying remote-terminal register view (rule 131). Read the actual source. An edition date, download date, date of title deed, date of completion, or date OS1 was ordered is not automatically the same date. **Never subtract one day routinely.** If the register header reads 'entries subsisting on 4 December 2026 at 10:35', enter **4 December 2026**, not 3 December.

PG12 section 4 says results cover from **one second past midnight at the start** of the specified search-from day, addressing multiple possible same-day versions of the register. Entering a previous day does **not** retrospectively start priority protection. Do not accept a date simply because a portal's drop-down permits selection.

For a **pending new title derived from a registered parent**, PG12 expects the search-from date to come from the register out of which it is being created. This is distinct from a genuine first registration of previously unregistered land, for which no parent register may exist; see PG12 section 6.3 and obtain case-specific HMLR guidance where the date is unclear. Establish the specific parent-title source(s) and scrutinise whether OS1 or OS2 and the relevant disposition/title scope are appropriate. Do not apply a mechanical 'title numbers must be identical' assertion to legitimate parent-title cases; obtain specialist review where a pending title is involved.

## Priority is a separate event

Under rule 148 priority starts when the official search application notice is entered on HMLR's day list, assuming the search is in order and not subsequently cancelled; the search-from date is **retrospective search coverage** only. PG12 section 5.2 explains the 30-working-day period ends at midnight at the end of the 30th working day **after the day the search was received**. Use the actual issued certificate's start and expiry date/time, including any delay between receipt and day-list entry. HMLR advises delivery of the protected registration application by **noon on the expiry date** to secure day-list entry before midnight; do not mistake noon for statutory expiry. Review subsequent or adverse entries and pending applications; priority applies only to the protectable disposition covered, within the searched extent, and it does not replace title review.

## Required source-evidence check

Record `title_number`, `source_title_number`, `official_copy_or_register_view`, `entries_subsisting_date`, `source_document_id`, `source_locator`, `search_form`, `applicants`, `protected_disposition`, `search_result_reference`, `certificate_priority_starts`, `certificate_priority_expires`, `adverse_entries`, `review_status`, and `reviewer`. Unknown values are **unknown**, never automatically 'clear'. Where multiple security titles are involved, check and record coverage for each affected title; OS1 for the whole and OS2 for part as appropriate. If evidence conflicts, stop automated population of the search-from date, identify discrepancy and require review; do not silently substitute an adjacent date. OS3 carries **no priority**.

### Structured form drafting guard

Where `src/conveyancing_skill/hmlr_forms.py` receives an OS1/OS2 record, `7.search_from_date` (OS1) or `8.search_from_date` (OS2) is only released for draft population with a `search_from_basis` object containing a verified source `type` (`official_copy`, `remote_register_view` or `parent_title_official_copy`), `title_number`, `entries_subsisting_date`, `document`, `locator`, and matching `evidence_id` tied to a reviewed evidence item, plus corresponding field evidence. Date strings may be ISO `YYYY-MM-DD` or unambiguous day-month-year text. A non-matching, ambiguous, unexplained previous-day, or unsupported value is left blank for manual review with a reason. For a parent-title route use explicit `pending_first_registration: true`, select the pending search mode, and provide `parent_title_relationship` with `pending_title_number`, `parent_title_number`, and a reviewed `evidence_id` identifying the document and locator that establish the relationship. Metadata records a human review, not independent proof. Unsupported first registrations remain for manual review. This is a preparatory guard, not independent authentication of a source document or licence to lodge the search.

### Examples

| Scenario | Expected behaviour |
| --- | --- |
| Official copy says subsisting 4 Dec 2026; OS1 proposed 4 Dec | Use 4 Dec, subject to source evidence and checking. |
| Official copy says subsisting 4 Dec; OS1 proposed 3 Dec | Flag discrepancy; withhold automatic date population. |
| Title edition 2023; subsisting date 4 Dec 2026 | Use 4 Dec, not edition year. |
| Official copy downloaded 5 Dec but header subsisting 4 Dec | Use 4 Dec. |
| Official copy missing or source date unavailable | Mark manual review; request evidence. |
| OS2 over part of title | Same date rule, plus plan/extent and disposition review. |
| Pending first registration with source parent title | Follow PG12 parent-title route, check parent title and review manually. |
| Search-from date 4 Dec; day-list entry 9 Dec | Priority begins on day-list entry, **not** 4 Dec. |

### Primary authorities

- Rule 131, Land Registration Rules 2003: https://www.legislation.gov.uk/uksi/2003/1417/article/131
- Rule 147, Land Registration Rules 2003: https://www.legislation.gov.uk/uksi/2003/1417/article/147
- Rule 148, Land Registration Rules 2003: https://www.legislation.gov.uk/uksi/2003/1417/article/148
- Rule 149, Land Registration Rules 2003: https://www.legislation.gov.uk/uksi/2003/1417/article/149
- HMLR PG12: https://www.gov.uk/government/publications/official-searches-and-outline-applications/practice-guide-12-official-searches-and-outline-applications
- HMLR OS1: https://www.gov.uk/government/publications/official-search-with-priority-whole-title-os1
- HMLR OS2: https://www.gov.uk/government/publications/official-search-with-priority-part-of-the-title-os2
- HMLR electronic OS1 guide: https://www.gov.uk/guidance/land-registry-portal-official-search-of-whole-with-priority

**Source status:** HMLR PG12 current page was last updated 28 July 2025 at the above verification date; check for amendments at point of use. This note does not replace a live source check, a real official copy, or solicitor approval.

### Paper form placement distinction

The verified OS1 panel 7 and OS2 panel 8 Word originals place the date entry under the registered-title search option. Their separate pending first-registration option refers to the date of the first-registration application and provides no separate parent-register date entry. A validated parent source date is therefore retained in the evidence log but withheld from that registered-title date space when pending mode is selected. Check the appropriate portal process or contact HMLR for case-specific guidance. Do not confuse a pending first registration with a pending new title arising from a registered title.
