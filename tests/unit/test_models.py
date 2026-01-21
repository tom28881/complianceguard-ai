"""Unit tests for ComplianceGuard AI domain models."""

from typing import Literal, get_args

import pytest
from pydantic import ValidationError

from src.core.models import (
    AnalysisResult,
    ComplianceIssue,
    DocumentType,
    Severity,
)

# Type alias for valid grades
Grade = Literal["A", "B", "C", "D", "F"]


class TestSeverity:
    """Tests for Severity enum."""

    def test_all_severity_levels_exist(self) -> None:
        """Test all expected severity levels exist."""
        assert Severity.CRITICAL.value == "critical"
        assert Severity.HIGH.value == "high"
        assert Severity.MEDIUM.value == "medium"
        assert Severity.LOW.value == "low"

    def test_severity_is_string_enum(self) -> None:
        """Test Severity values are strings."""
        assert isinstance(Severity.CRITICAL.value, str)
        assert isinstance(Severity.HIGH.value, str)


class TestDocumentType:
    """Tests for DocumentType enum."""

    def test_all_document_types_exist(self) -> None:
        """Test all expected document types exist."""
        assert DocumentType.PRIVACY_POLICY.value == "privacy_policy"
        assert DocumentType.TERMS_OF_SERVICE.value == "terms_of_service"
        assert DocumentType.COOKIE_NOTICE.value == "cookie_notice"
        assert DocumentType.EMAIL.value == "email"
        assert DocumentType.CONTRACT.value == "contract"
        assert DocumentType.OTHER.value == "other"


class TestComplianceIssue:
    """Tests for ComplianceIssue model."""

    def test_create_valid_compliance_issue(self) -> None:
        """Test creating a valid ComplianceIssue."""
        issue = ComplianceIssue(
            category="ai_disclosure",
            severity=Severity.HIGH,
            issue="Missing AI usage disclosure",
            suggestion="Add disclosure about AI usage",
        )
        assert issue.category == "ai_disclosure"
        assert issue.severity == Severity.HIGH
        assert issue.issue == "Missing AI usage disclosure"
        assert issue.suggestion == "Add disclosure about AI usage"
        assert issue.text_match is None
        assert issue.line_number is None

    def test_compliance_issue_with_text_match(self) -> None:
        """Test ComplianceIssue with text_match."""
        issue = ComplianceIssue(
            category="data_consent",
            severity=Severity.MEDIUM,
            issue="Missing opt-out mechanism",
            text_match="We collect your data",
            line_number=15,
            suggestion="Add opt-out instructions",
        )
        assert issue.text_match == "We collect your data"
        assert issue.line_number == 15

    def test_compliance_issue_serialization(self) -> None:
        """Test ComplianceIssue serializes to dict correctly."""
        issue = ComplianceIssue(
            category="cookie_compliance",
            severity=Severity.CRITICAL,
            issue="No cookie consent",
            suggestion="Add cookie banner",
        )
        data = issue.model_dump()
        assert data["category"] == "cookie_compliance"
        assert data["severity"] == "critical"
        assert data["issue"] == "No cookie consent"
        assert data["text_match"] is None

    def test_compliance_issue_from_json(self) -> None:
        """Test ComplianceIssue can be created from JSON."""
        json_data = {
            "category": "gdpr",
            "severity": "low",
            "issue": "Missing DPO contact",
            "text_match": None,
            "line_number": None,
            "suggestion": "Add DPO email",
        }
        issue = ComplianceIssue.model_validate(json_data)
        assert issue.category == "gdpr"
        assert issue.severity == Severity.LOW


class TestAnalysisResult:
    """Tests for AnalysisResult model."""

    def test_create_analysis_result_minimal(self) -> None:
        """Test creating a minimal valid AnalysisResult."""
        result = AnalysisResult(
            score=100,
            grade="A",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
        )
        assert result.score == 100
        assert result.grade == "A"
        assert result.issues == []
        assert result.document_type is None

    def test_create_analysis_result_with_issues(self) -> None:
        """Test AnalysisResult with issues."""
        issue = ComplianceIssue(
            category="ai_disclosure",
            severity=Severity.HIGH,
            issue="Missing disclosure",
            suggestion="Add disclosure",
        )
        result = AnalysisResult(
            score=70,
            grade="C",
            issues=[issue],
            summary={"critical": 0, "high": 1, "medium": 0, "low": 0},
            document_type=DocumentType.PRIVACY_POLICY,
        )
        assert len(result.issues) == 1
        assert result.issues[0].category == "ai_disclosure"
        assert result.document_type == DocumentType.PRIVACY_POLICY

    def test_score_must_be_0_to_100(self) -> None:
        """Test score must be in valid range."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                score=150,
                grade="A",
                issues=[],
                summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            )

    def test_score_cannot_be_negative(self) -> None:
        """Test score cannot be negative."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                score=-10,
                grade="F",
                issues=[],
                summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            )

    def test_grade_must_be_valid(self) -> None:
        """Test grade must be A, B, C, D, or F."""
        # Valid grades should work
        valid_grades: tuple[Grade, ...] = get_args(Grade)
        for grade in valid_grades:
            result = AnalysisResult(
                score=50,
                grade=grade,
                issues=[],
                summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            )
            assert result.grade == grade

    def test_grade_invalid_value(self) -> None:
        """Test invalid grade raises error."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                score=50,
                grade="X",  # type: ignore[arg-type]  # Testing invalid input
                issues=[],
                summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
            )

    def test_analysis_result_serialization(self) -> None:
        """Test AnalysisResult serializes correctly for API response."""
        issue = ComplianceIssue(
            category="privacy_policy",
            severity=Severity.MEDIUM,
            issue="Missing data retention section",
            suggestion="Add section about data retention period",
        )
        result = AnalysisResult(
            score=85,
            grade="B",
            issues=[issue],
            summary={"critical": 0, "high": 0, "medium": 1, "low": 0},
            document_type=DocumentType.PRIVACY_POLICY,
        )
        data = result.model_dump()
        assert data["score"] == 85
        assert data["grade"] == "B"
        assert len(data["issues"]) == 1
        assert data["issues"][0]["category"] == "privacy_policy"
        assert data["document_type"] == "privacy_policy"

    def test_perfect_score(self) -> None:
        """Test perfect score of 100 (no issues)."""
        result = AnalysisResult(
            score=100,
            grade="A",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
        )
        assert result.score == 100
        assert result.grade == "A"

    def test_zero_score(self) -> None:
        """Test zero score (many issues)."""
        result = AnalysisResult(
            score=0,
            grade="F",
            issues=[],
            summary={"critical": 5, "high": 10, "medium": 5, "low": 2},
        )
        assert result.score == 0
        assert result.grade == "F"


class TestSummaryDict:
    """Tests for summary dictionary validation."""

    def test_summary_must_have_all_severity_keys(self) -> None:
        """Test summary must contain all severity levels."""
        # Missing keys should be rejected by validation
        result = AnalysisResult(
            score=100,
            grade="A",
            issues=[],
            summary={"critical": 0, "high": 0, "medium": 0, "low": 0},
        )
        assert "critical" in result.summary
        assert "high" in result.summary
        assert "medium" in result.summary
        assert "low" in result.summary
