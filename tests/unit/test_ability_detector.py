"""Unit tests for AbilityBiasDetector."""

import pytest

from src.core.detectors.ability import AbilityBiasDetector
from src.core.models import BiasSeverity, BiasType


class TestAbilityBiasDetector:
    """Tests for AbilityBiasDetector."""

    @pytest.fixture
    def detector(self) -> AbilityBiasDetector:
        """Create detector instance for testing."""
        return AbilityBiasDetector()

    # === Basic Functionality Tests ===

    def test_detector_type(self, detector: AbilityBiasDetector) -> None:
        """Test detector returns correct type identifier."""
        assert detector.detector_type == "ability"

    def test_no_bias_in_neutral_text(self, detector: AbilityBiasDetector) -> None:
        """Test no flags for neutral text."""
        text = "We are looking for a skilled software engineer with Python experience."
        result = detector.detect(text)
        assert len(result.flags) == 0
        assert result.confidence >= 0.8

    def test_result_has_correct_detector_type(self, detector: AbilityBiasDetector) -> None:
        """Test DetectorResult has correct detector_type."""
        result = detector.detect("Some text here.")
        assert result.detector_type == "ability"

    # === Physical Requirements Detection ===

    def test_detects_must_be_able_to_lift(self, detector: AbilityBiasDetector) -> None:
        """Test detection of lifting requirements."""
        text = "Candidate must be able to lift boxes during warehouse duties."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        flag = result.flags[0]
        assert flag.bias_type == BiasType.ABILITY
        assert flag.severity == BiasSeverity.HIGH

    def test_detects_must_be_able_to_stand(self, detector: AbilityBiasDetector) -> None:
        """Test detection of standing requirements."""
        text = "You must be able to stand for the duration of your shift."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert any("stand" in f.phrase.lower() for f in result.flags)

    def test_detects_must_be_able_to_walk(self, detector: AbilityBiasDetector) -> None:
        """Test detection of walking requirements."""
        text = "Employee must be able to walk between departments."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_physically_fit(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'physically fit' requirement."""
        text = "We need someone who is physically fit for this demanding role."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    def test_detects_able_bodied(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'able-bodied' as directly ableist."""
        text = "Looking for able-bodied individuals to join our team."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    def test_detects_no_physical_limitations(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'no physical limitations'."""
        text = "Candidates should have no physical limitations."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    # === Sensory Requirements Detection ===

    def test_detects_must_be_able_to_see(self, detector: AbilityBiasDetector) -> None:
        """Test detection of vision requirements."""
        text = "Applicant must be able to see small details on screen."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    def test_detects_must_be_able_to_hear(self, detector: AbilityBiasDetector) -> None:
        """Test detection of hearing requirements."""
        text = "You must be able to hear the telephone in a crowded office."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_normal_vision(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'normal vision' requirement."""
        text = "Normal vision is required for this position."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_normal_hearing(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'normal hearing' requirement."""
        text = "Candidates must have normal hearing abilities."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_perfect_vision(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'perfect vision'."""
        text = "Perfect vision is essential for quality control."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    # === Mental Health Stigma Detection ===

    def test_detects_mentally_stable(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'mentally stable' as stigmatizing."""
        text = "We need someone who is mentally stable under pressure."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    def test_detects_emotionally_stable(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'emotionally stable'."""
        text = "An emotionally stable candidate is preferred."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_no_mental_health_issues(self, detector: AbilityBiasDetector) -> None:
        """Test detection of explicit mental health discrimination."""
        text = "Applicants should have no mental health issues."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    def test_detects_thick_skin(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'thick skin' requirement."""
        text = "You'll need thick skin to work in our fast-paced environment."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    # === Cognitive/Neurodivergent Detection ===

    def test_detects_must_multitask(self, detector: AbilityBiasDetector) -> None:
        """Test detection of multitasking requirements."""
        text = "You must multitask effectively in this role."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.MEDIUM

    def test_detects_juggle_multiple(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'juggle multiple' as unclear requirement."""
        text = "Ability to juggle multiple projects simultaneously."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_fast_learner(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'fast learner' requirement."""
        text = "We need a fast learner who can hit the ground running."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_quick_thinker(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'quick thinker'."""
        text = "Looking for a quick thinker to solve problems on the fly."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    # === Ableist Idioms Detection ===

    def test_detects_turn_blind_eye(self, detector: AbilityBiasDetector) -> None:
        """Test detection of ableist idiom 'turn a blind eye'."""
        text = "We don't turn a blind eye to quality issues."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    def test_detects_fall_on_deaf_ears(self, detector: AbilityBiasDetector) -> None:
        """Test detection of ableist idiom 'fall on deaf ears'."""
        text = "Your concerns won't fall on deaf ears here."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_crippled_by(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'crippled by' as ableist language."""
        text = "Don't let your team be crippled by technical debt."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.HIGH

    def test_detects_lame_excuse(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'lame' as ableist slur."""
        text = "We don't accept lame excuses for missing deadlines."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_hit_ground_running(self, detector: AbilityBiasDetector) -> None:
        """Test detection of 'hit the ground running'."""
        text = "Looking for someone who can hit the ground running."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert result.flags[0].severity == BiasSeverity.MEDIUM

    # === Physical Patterns (Regex) Detection ===

    def test_detects_lift_weight_pattern(self, detector: AbilityBiasDetector) -> None:
        """Test detection of specific weight lifting requirements."""
        text = "Must be able to lift up to 50 lbs regularly."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_lift_kg_pattern(self, detector: AbilityBiasDetector) -> None:
        """Test detection of kilogram lifting requirements."""
        text = "Ability to lift 25 kg boxes."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_stand_hours_pattern(self, detector: AbilityBiasDetector) -> None:
        """Test detection of standing duration requirements."""
        text = "Must be able to stand for up to 8 hours per shift."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_detects_sit_hours_pattern(self, detector: AbilityBiasDetector) -> None:
        """Test detection of sitting duration requirements."""
        text = "Ability to sit for 6 hours at a desk."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    # === Multiple Bias Detection ===

    def test_detects_multiple_ability_biases(self, detector: AbilityBiasDetector) -> None:
        """Test detection of multiple ableist terms in one text."""
        text = (
            "We need a physically fit, fast learner who must be able to stand "
            "for extended periods and has normal vision."
        )
        result = detector.detect(text)
        assert len(result.flags) >= 3

    # === Position and Metadata Tests ===

    def test_position_tracking(self, detector: AbilityBiasDetector) -> None:
        """Test that position tracking is accurate."""
        text = "We need an able-bodied worker."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        flag = result.flags[0]
        start, end = flag.position
        assert "able-bodied" in text[start:end].lower()

    def test_case_insensitive_detection(self, detector: AbilityBiasDetector) -> None:
        """Test detection works regardless of case."""
        text = "Looking for PHYSICALLY FIT candidates."
        result = detector.detect(text)
        assert len(result.flags) >= 1

    def test_provides_explanations(self, detector: AbilityBiasDetector) -> None:
        """Test that flags include explanations."""
        text = "Must be able to lift heavy objects."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        assert len(result.flags[0].explanation) > 0

    def test_provides_suggestions(self, detector: AbilityBiasDetector) -> None:
        """Test that flags include suggestions when available."""
        text = "You must be able to stand for long periods."
        result = detector.detect(text)
        assert len(result.flags) >= 1
        flag = result.flags[0]
        assert flag.suggestion is not None

    # === Edge Cases ===

    def test_empty_text(self, detector: AbilityBiasDetector) -> None:
        """Test handling of empty text."""
        result = detector.detect("")
        assert len(result.flags) == 0

    def test_whitespace_only_text(self, detector: AbilityBiasDetector) -> None:
        """Test handling of whitespace-only text."""
        result = detector.detect("   \n\t  ")
        assert len(result.flags) == 0

    def test_confidence_for_long_text(self, detector: AbilityBiasDetector) -> None:
        """Test confidence is higher for longer text."""
        short_text = "A job."
        long_text = "We are looking for a software engineer. " * 20
        short_result = detector.detect(short_text)
        long_result = detector.detect(long_text)
        assert long_result.confidence >= short_result.confidence

    # === Inclusive Language (should NOT flag) ===

    def test_allows_with_accommodations(self, detector: AbilityBiasDetector) -> None:
        """Test that inclusive language with accommodations is allowed."""
        text = "Ability to move materials with or without reasonable accommodation."
        result = detector.detect(text)
        # Should not flag inclusive language
        assert len(result.flags) == 0

    def test_allows_corrected_vision(self, detector: AbilityBiasDetector) -> None:
        """Test that 'corrected vision' is allowed."""
        text = "Vision adequate for screen work, corrected vision acceptable."
        result = detector.detect(text)
        assert len(result.flags) == 0

    def test_allows_neutral_communication(self, detector: AbilityBiasDetector) -> None:
        """Test that neutral communication requirements are allowed."""
        text = "Excellent communication skills required for customer interaction."
        result = detector.detect(text)
        assert len(result.flags) == 0
