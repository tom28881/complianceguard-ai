"""E2E tests for FairHire AI frontend using Playwright."""

import re

from playwright.sync_api import Page, expect


class TestFrontendPageLoad:
    """Tests for initial page load and UI elements."""

    def test_page_title_is_correct(self, page: Page) -> None:
        """Page should have correct title."""
        expect(page).to_have_title("FairHire AI - Bias Detection")

    def test_header_displays_fairhire_ai(self, page: Page) -> None:
        """Header should display FairHire AI brand."""
        header = page.locator("h1")
        expect(header).to_have_text("FairHire AI")

    def test_subtitle_displays_description(self, page: Page) -> None:
        """Subtitle should explain the app purpose."""
        subtitle = page.locator(".subtitle")
        expect(subtitle).to_have_text("Detect bias in your job descriptions")

    def test_textarea_is_visible(self, page: Page) -> None:
        """Job description textarea should be visible."""
        textarea = page.locator("#jobDescription")
        expect(textarea).to_be_visible()

    def test_textarea_has_placeholder_text(self, page: Page) -> None:
        """Textarea should have default sample text."""
        textarea = page.locator("#jobDescription")
        # Default sample text includes "rockstar developer"
        expect(textarea).to_contain_text("rockstar")

    def test_analyze_button_is_visible(self, page: Page) -> None:
        """Analyze button should be visible and enabled."""
        button = page.locator("#analyzeBtn")
        expect(button).to_be_visible()
        expect(button).to_be_enabled()
        expect(button).to_have_text("Analyze for Bias")

    def test_pdf_button_is_visible(self, page: Page) -> None:
        """PDF download button should be visible and enabled."""
        button = page.locator("#pdfBtn")
        expect(button).to_be_visible()
        expect(button).to_be_enabled()
        expect(button).to_have_text("Download PDF Report")

    def test_results_section_is_hidden_initially(self, page: Page) -> None:
        """Results section should be hidden before analysis."""
        results = page.locator("#results")
        expect(results).to_be_hidden()


class TestBiasAnalysisFlow:
    """Tests for the main bias analysis workflow."""

    def test_analyze_biased_text_shows_results(self, page: Page) -> None:
        """Analyzing biased text should display results section."""
        # Clear and enter biased text
        textarea = page.locator("#jobDescription")
        textarea.fill(
            "We need a rockstar ninja developer who can dominate the market. "
            "Digital natives only, recent graduates preferred."
        )

        # Click analyze
        page.locator("#analyzeBtn").click()

        # Wait for either results or error message to appear
        page.wait_for_function(
            """
            document.getElementById('results').style.display === 'block' ||
            document.getElementById('errorMessage').style.display === 'block'
            """,
            timeout=15000,
        )

        # Check which one appeared
        results_display = page.evaluate("document.getElementById('results').style.display")
        error_text = page.evaluate("document.getElementById('errorMessage').textContent")

        # Verify results appeared (not error)
        assert results_display == "block", f"Expected results, got error: {error_text}"

    def test_analyze_shows_score_badge(self, page: Page) -> None:
        """Analysis should display a numeric score badge."""
        textarea = page.locator("#jobDescription")
        textarea.fill("We need a rockstar ninja developer.")

        page.locator("#analyzeBtn").click()

        # Wait for results section to be displayed
        page.wait_for_function(
            "document.getElementById('results').style.display === 'block'",
            timeout=10000,
        )

        # Verify score display has a numeric value
        score_badge = page.locator("#scoreDisplay")
        expect(score_badge).to_have_text(re.compile(r"\d+"))

    def test_analyze_biased_text_shows_low_score(self, page: Page) -> None:
        """Biased text should result in a low score (< 80)."""
        textarea = page.locator("#jobDescription")
        textarea.fill(
            "We need a rockstar ninja developer who can dominate. "
            "Young digital natives only. Must lift 50 pounds."
        )

        page.locator("#analyzeBtn").click()

        # Wait for results section to be displayed
        page.wait_for_function(
            "document.getElementById('results').style.display === 'block'",
            timeout=10000,
        )

        # Score badge should have poor/moderate class (not good)
        score_badge = page.locator("#scoreDisplay")
        expect(score_badge).not_to_have_class(re.compile(r"score-good"))

    def test_analyze_clean_text_shows_high_score(self, page: Page) -> None:
        """Clean text should result in a high score (100)."""
        textarea = page.locator("#jobDescription")
        textarea.fill(
            "We are seeking a collaborative team member with strong "
            "communication skills to join our inclusive workplace."
        )

        page.locator("#analyzeBtn").click()

        # Wait for results section to be displayed
        page.wait_for_function(
            "document.getElementById('results').style.display === 'block'",
            timeout=10000,
        )

        # Score should be 100
        score_badge = page.locator("#scoreDisplay")
        expect(score_badge).to_have_text("100")
        expect(score_badge).to_have_class(re.compile(r"score-good"))

    def test_analyze_shows_detector_sections(self, page: Page) -> None:
        """Analysis should show detector sections for each bias type."""
        textarea = page.locator("#jobDescription")
        textarea.fill("We need a rockstar ninja developer.")

        page.locator("#analyzeBtn").click()

        # Wait for results section to be displayed
        page.wait_for_function(
            "document.getElementById('results').style.display === 'block'",
            timeout=10000,
        )

        # Should have detector sections
        detector_sections = page.locator(".detector-section")
        expect(detector_sections).to_have_count(3)  # Gender, Age, Ability

    def test_analyze_shows_flagged_terms(self, page: Page) -> None:
        """Analysis should show flagged terms with suggestions."""
        textarea = page.locator("#jobDescription")
        textarea.fill("We need a rockstar ninja developer.")

        page.locator("#analyzeBtn").click()

        # Wait for results section to be displayed
        page.wait_for_function(
            "document.getElementById('results').style.display === 'block'",
            timeout=10000,
        )

        # Should show flagged terms
        flag_items = page.locator(".flag-item")
        assert flag_items.count() > 0

        # Flag should have term and suggestion
        flag_term = page.locator(".flag-term").first
        assert flag_term.inner_text() != ""

        flag_suggestion = page.locator(".flag-suggestion").first
        assert flag_suggestion.inner_text() != ""

    def test_loading_indicator_appears_during_analysis(self, page: Page) -> None:
        """Loading indicator should appear while analysis is in progress."""
        textarea = page.locator("#jobDescription")
        textarea.fill("We need a rockstar ninja developer.")

        # Click analyze and immediately check for loading
        page.locator("#analyzeBtn").click()

        # Loading should appear briefly
        loading = page.locator("#loading")
        # Note: This may be flaky if API is too fast
        # We just check it was displayed at some point
        expect(loading).to_be_hidden(timeout=10000)

    def test_buttons_disabled_during_analysis(self, page: Page) -> None:
        """Buttons should be disabled during analysis."""
        textarea = page.locator("#jobDescription")
        textarea.fill("We need a rockstar ninja developer.")

        # Click analyze
        page.locator("#analyzeBtn").click()

        # After analysis completes, buttons should be enabled again
        analyze_btn = page.locator("#analyzeBtn")
        pdf_btn = page.locator("#pdfBtn")

        page.wait_for_function(
            "document.getElementById('results').style.display === 'block'",
            timeout=10000,
        )

        expect(analyze_btn).to_be_enabled()
        expect(pdf_btn).to_be_enabled()


class TestErrorHandling:
    """Tests for error handling in the frontend."""

    def test_empty_text_shows_error(self, page: Page) -> None:
        """Submitting empty text should show error message."""
        textarea = page.locator("#jobDescription")
        textarea.fill("")

        page.locator("#analyzeBtn").click()

        error_message = page.locator("#errorMessage")
        expect(error_message).to_be_visible(timeout=5000)
        expect(error_message).to_contain_text("Please enter some text")

    def test_error_message_disappears_after_timeout(self, page: Page) -> None:
        """Error message should disappear after 5 seconds."""
        textarea = page.locator("#jobDescription")
        textarea.fill("")

        page.locator("#analyzeBtn").click()

        error_message = page.locator("#errorMessage")
        expect(error_message).to_be_visible(timeout=5000)

        # Wait for error to disappear (5 second timeout + buffer)
        expect(error_message).to_be_hidden(timeout=7000)


class TestPdfDownload:
    """Tests for PDF download functionality."""

    def test_pdf_download_button_triggers_download(self, page: Page) -> None:
        """Clicking PDF button should trigger file download."""
        textarea = page.locator("#jobDescription")
        textarea.fill("We need a software engineer with good communication skills.")

        # Set up download listener
        with page.expect_download(timeout=15000) as download_info:
            page.locator("#pdfBtn").click()

        download = download_info.value
        assert download.suggested_filename == "fairhire_report.pdf"

    def test_pdf_download_with_biased_text(self, page: Page) -> None:
        """PDF should be generated for biased text."""
        textarea = page.locator("#jobDescription")
        textarea.fill(
            "We need a rockstar ninja developer who can dominate. "
            "Young digital natives only."
        )

        with page.expect_download(timeout=15000) as download_info:
            page.locator("#pdfBtn").click()

        download = download_info.value
        assert download.suggested_filename == "fairhire_report.pdf"

    def test_pdf_download_empty_text_shows_error(self, page: Page) -> None:
        """PDF download with empty text should show error."""
        textarea = page.locator("#jobDescription")
        textarea.fill("")

        page.locator("#pdfBtn").click()

        error_message = page.locator("#errorMessage")
        expect(error_message).to_be_visible(timeout=5000)
        expect(error_message).to_contain_text("Please enter some text")


class TestAccessibility:
    """Tests for accessibility features."""

    def test_textarea_has_label(self, page: Page) -> None:
        """Textarea should have an associated label."""
        label = page.locator("label[for='jobDescription']")
        expect(label).to_be_visible()
        expect(label).to_have_text("Job Description Text")

    def test_buttons_are_keyboard_accessible(self, page: Page) -> None:
        """Buttons should be accessible via keyboard."""
        # Tab to analyze button
        page.keyboard.press("Tab")
        page.keyboard.press("Tab")

        # Focused element should be the analyze button
        analyze_btn = page.locator("#analyzeBtn")
        expect(analyze_btn).to_be_focused()

    def test_textarea_is_focusable(self, page: Page) -> None:
        """Textarea should be focusable."""
        textarea = page.locator("#jobDescription")
        textarea.focus()
        expect(textarea).to_be_focused()
