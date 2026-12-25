"""Table-driven contract tests for codecounsel.events.validate."""
import unittest

from codecounsel.events import SCHEMAS, validate

EVIDENCE = [{"quote": "q", "line": 1}]
SHA = "a" * 64


def base(kind):
    return {
        "matter.intake": {"title": "t", "jurisdiction": "England and Wales", "client_ref": "C1", "summary": "s"},
        "document.received": {"doc_id": "D1", "version": "v1", "text": "hello", "title": "T", "document_type": "contract"},
        "deadline.observed": {"key": "k", "label": "l", "due_date": "2027-01-04", "evidence": EVIDENCE},
        "transaction.condition": {"key": "k", "label": "l", "status": "outstanding", "evidence": EVIDENCE},
        "contract.obligation": {"key": "k", "label": "l", "due_date": "2027-01-04", "evidence": EVIDENCE},
        "knowledge.candidate": {"key": "k", "title": "t", "evidence": EVIDENCE},
        "activity.logged": {"key": "a", "description": "d", "minutes": 5, "performed_on": "2027-01-04", "actor": "R"},
        "regulation.observed": {
            "source_id": "s", "url": "https://www.gov.uk/x", "sha": SHA, "previous_sha": SHA,
            "observed_on": "2027-01-04", "tags": [],
        },
        "report.requested": {"as_of": "2027-01-04"},
        "tick": {"as_of": "2027-01-04"},
        "artifact.created": {"artifact_id": "A1"},
    }[kind]


class EventContractTests(unittest.TestCase):
    def assert_valid(self, kind, payload):
        self.assertEqual(validate(kind, payload), payload)

    def assert_invalid(self, kind, payload):
        with self.assertRaises(ValueError) as ctx:
            validate(kind, payload)
        return str(ctx.exception)

    def test_every_schema_has_a_minimal_valid_payload(self):
        for kind in SCHEMAS:
            with self.subTest(kind=kind):
                self.assert_valid(kind, base(kind))

    def test_identifier_length_bounds(self):
        cases = [("a", True), ("A" * 128, True), ("A" * 129, False), ("", False), ("-lead", False),
                 ("has space", False), ("path/slash", False), ("a.b:c_d-9", True), (9, False)]
        for value, ok in cases:
            with self.subTest(value=value):
                payload = {**base("deadline.observed"), "key": value}
                if ok:
                    self.assert_valid("deadline.observed", payload)
                else:
                    self.assert_invalid("deadline.observed", payload)

    def test_identifier_rejects_leading_separators_and_unicode(self):
        for value in ["_a", ".a", ":a", "café", "a\n"]:
            with self.subTest(value=value):
                self.assert_invalid("deadline.observed", {**base("deadline.observed"), "key": value})

    def test_day_format_bounds(self):
        cases = [("2027-01-04", True), ("2028-02-29", True), ("2027-02-29", False),
                 ("2027-1-4", False), ("20270104", False), ("2027-13-01", False),
                 ("2027-01-04T00:00:00", False), (20270104, False), ("", False)]
        for value, ok in cases:
            with self.subTest(value=value):
                payload = {**base("tick"), "as_of": value}
                if ok:
                    self.assert_valid("tick", payload)
                else:
                    self.assert_invalid("tick", payload)

    def test_minutes_integer_bounds(self):
        cases = [(1, True), (1440, True), (60, True), (0, False), (1441, False),
                 (True, False), (False, False), (1.0, False), ("5", False)]
        for value, ok in cases:
            with self.subTest(value=value):
                payload = {**base("activity.logged"), "minutes": value}
                if ok:
                    self.assert_valid("activity.logged", payload)
                else:
                    self.assert_invalid("activity.logged", payload)

    def test_tag_boundaries(self):
        cases = [([], True), (["litigation"], True), ([f"t{i}" for i in range(50)], True),
                 ([f"t{i}" for i in range(51)], False), (["x" * 100], True), (["x" * 101], False),
                 ("litigation", False), ([1], False), ([None], False)]
        for value, ok in cases:
            with self.subTest(value=value):
                payload = {**base("matter.intake"), "tags": value}
                if ok:
                    self.assert_valid("matter.intake", payload)
                else:
                    self.assert_invalid("matter.intake", payload)

    def test_evidence_list_boundaries(self):
        cases = [([], False), (["q"], False), (EVIDENCE, True), ([{} for _ in range(100)], True),
                 ([{} for _ in range(101)], False), ({"quote": "q"}, False)]
        for value, ok in cases:
            with self.subTest(size=len(value) if isinstance(value, list) else value):
                payload = {**base("deadline.observed"), "evidence": value}
                if ok:
                    self.assert_valid("deadline.observed", payload)
                else:
                    self.assert_invalid("deadline.observed", payload)

    def test_practice_values(self):
        for practice in ["conveyancing", "litigation", "corporate", "commercial", "employment", "regulatory", "other"]:
            with self.subTest(practice=practice):
                self.assert_valid("matter.intake", {**base("matter.intake"), "practice": practice})
        for practice in ["", "family", "LITIGATION", None]:
            with self.subTest(practice=practice):
                self.assert_invalid("matter.intake", {**base("matter.intake"), "practice": practice})

    def test_document_type_values(self):
        for kind in ["correspondence", "contract", "evidence", "transaction", "precedent", "other"]:
            with self.subTest(kind=kind):
                self.assert_valid("document.received", {**base("document.received"), "document_type": kind})
        for kind in ["invoice", "", None]:
            with self.subTest(kind=kind):
                self.assert_invalid("document.received", {**base("document.received"), "document_type": kind})

    def test_condition_status_values(self):
        for status in ["outstanding", "satisfied_claimed", "waived_claimed", "not_applicable_claimed"]:
            with self.subTest(status=status):
                self.assert_valid("transaction.condition", {**base("transaction.condition"), "status": status})
        for status in ["satisfied", "", None]:
            with self.subTest(status=status):
                self.assert_invalid("transaction.condition", {**base("transaction.condition"), "status": status})

    def test_hash_format(self):
        for value in [SHA, "0" * 64]:
            with self.subTest(sha=value):
                self.assert_valid("regulation.observed", {**base("regulation.observed"), "sha": value})
        for value in ["A" * 64, "a" * 63, "a" * 65, "g" * 64, None]:
            with self.subTest(sha=value):
                self.assert_invalid("regulation.observed", {**base("regulation.observed"), "sha": value})

    def test_boolean_flags(self):
        self.assert_valid("regulation.observed", {**base("regulation.observed"), "text_changed": True})
        self.assert_valid("regulation.observed", {**base("regulation.observed"), "text_changed": False})
        for value in [1, 0, "true", None, "yes"]:
            with self.subTest(value=value):
                self.assert_invalid("regulation.observed", {**base("regulation.observed"), "text_changed": value})

    def test_conflict_review_cannot_be_false(self):
        payload = {**base("matter.intake"), "conflict_review_required": True}
        self.assert_valid("matter.intake", payload)
        for value in [False, None, 1, "yes"]:
            with self.subTest(value=value):
                self.assert_invalid("matter.intake", {**base("matter.intake"), "conflict_review_required": value})

    def test_unknown_kind_and_payload_type(self):
        self.assertIn("unknown event kind", self.assert_invalid("unknown.event", {}))
        self.assertIn("unknown event kind", self.assert_invalid("tick", []))
        self.assertIn("unknown event kind", self.assert_invalid("tick", "2027-01-04"))

    def test_missing_and_extra_fields(self):
        payload = dict(base("tick"))
        del payload["as_of"]
        self.assertIn("missing=", self.assert_invalid("tick", payload))
        self.assertIn("extra=", self.assert_invalid("tick", {**base("tick"), "unexpected": "x"}))
        self.assertIn("extra=", self.assert_invalid("tick", {**base("tick"), "kind": "tick"}))

    def test_empty_text_fields_are_rejected(self):
        self.assert_invalid("matter.intake", {**base("matter.intake"), "title": "   "})
        self.assert_invalid("matter.intake", {**base("matter.intake"), "summary": ""})
        self.assert_invalid("matter.intake", {**base("matter.intake"), "title": None})

    def test_oversized_text_is_rejected(self):
        payload = {**base("document.received"), "text": "x" * 2_000_001}
        self.assertIn("missing or oversized text", self.assert_invalid("document.received", payload))

    def test_oversized_generic_field_is_rejected(self):
        payload = {**base("matter.intake"), "title": "x" * 5001}
        self.assertIn("missing or oversized text", self.assert_invalid("matter.intake", payload))


if __name__ == "__main__":
    unittest.main()
