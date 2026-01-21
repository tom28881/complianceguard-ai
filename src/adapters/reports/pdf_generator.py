"""PDF report generator for FairHire AI analysis results."""

import io
from typing import Any, BinaryIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from src.core.models import AnalysisResult, BiasFlag, BiasSeverity


class PDFReportGenerator:
    """Generates professional PDF reports from bias analysis results.

    Uses ReportLab to create structured reports with:
    - Header with title and timestamp
    - Overall score with color coding
    - Detailed table of bias flags
    - Severity indicators
    """

    DEFAULT_TITLE = "FairHire AI Bias Analysis Report"

    # Color scheme for severity levels
    SEVERITY_COLORS = {
        BiasSeverity.HIGH: colors.Color(0.9, 0.2, 0.2),  # Red
        BiasSeverity.MEDIUM: colors.Color(0.9, 0.6, 0.1),  # Orange
        BiasSeverity.LOW: colors.Color(0.9, 0.8, 0.1),  # Yellow
    }

    # Score color thresholds
    SCORE_COLORS = {
        "excellent": colors.Color(0.2, 0.7, 0.3),  # Green (80-100)
        "good": colors.Color(0.5, 0.7, 0.2),  # Light green (60-79)
        "fair": colors.Color(0.9, 0.6, 0.1),  # Orange (40-59)
        "poor": colors.Color(0.9, 0.2, 0.2),  # Red (0-39)
    }

    def __init__(self, title: str | None = None) -> None:
        """Initialize PDF generator with optional custom title.

        Args:
            title: Custom report title. Defaults to DEFAULT_TITLE.
        """
        self.title = title or self.DEFAULT_TITLE
        self._styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self) -> None:
        """Configure custom paragraph styles for the report."""
        self._styles.add(
            ParagraphStyle(
                name="ReportTitle",
                parent=self._styles["Heading1"],
                fontSize=24,
                spaceAfter=20,
                textColor=colors.Color(0.2, 0.2, 0.4),
            )
        )
        self._styles.add(
            ParagraphStyle(
                name="ScoreDisplay",
                parent=self._styles["Normal"],
                fontSize=48,
                alignment=1,  # Center
                spaceAfter=10,
            )
        )
        self._styles.add(
            ParagraphStyle(
                name="SectionHeader",
                parent=self._styles["Heading2"],
                fontSize=14,
                spaceBefore=20,
                spaceAfter=10,
                textColor=colors.Color(0.3, 0.3, 0.5),
            )
        )
        self._styles.add(
            ParagraphStyle(
                name="SummaryText",
                parent=self._styles["Normal"],
                fontSize=12,
                spaceAfter=15,
            )
        )

    def generate(self, analysis_result: AnalysisResult) -> bytes:
        """Generate PDF report as bytes.

        Args:
            analysis_result: The bias analysis result to render.

        Returns:
            PDF content as bytes.
        """
        buffer = io.BytesIO()
        self.generate_to_buffer(analysis_result, buffer)
        buffer.seek(0)
        return buffer.read()

    def generate_to_buffer(
        self, analysis_result: AnalysisResult, buffer: BinaryIO
    ) -> None:
        """Generate PDF report and write to a buffer.

        Args:
            analysis_result: The bias analysis result to render.
            buffer: A writable binary buffer (e.g., BytesIO or file).
        """
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        story: list[Paragraph | Spacer | Table] = []

        # Title
        story.append(Paragraph(self.title, self._styles["ReportTitle"]))

        # Timestamp
        story.append(
            Paragraph(
                f"Generated: {analysis_result.timestamp}",
                self._styles["Normal"],
            )
        )
        story.append(Spacer(1, 10 * mm))

        # Overall Score Section
        story.append(Paragraph("Overall Score", self._styles["SectionHeader"]))
        score_color = self._get_score_color(analysis_result.overall_score)
        score_text = f'<font color="#{self._color_to_hex(score_color)}">{analysis_result.overall_score}/100</font>'
        story.append(Paragraph(score_text, self._styles["ScoreDisplay"]))

        # Summary
        story.append(Paragraph(analysis_result.summary, self._styles["SummaryText"]))
        story.append(Spacer(1, 10 * mm))

        # Bias Flags Table
        all_flags = self._collect_all_flags(analysis_result)
        if all_flags:
            story.append(Paragraph("Detected Bias Indicators", self._styles["SectionHeader"]))
            story.append(self._create_flags_table(all_flags))
        else:
            story.append(
                Paragraph(
                    "No bias indicators were detected in the analyzed text.",
                    self._styles["SummaryText"],
                )
            )

        doc.build(story)

    def _get_score_color(self, score: int) -> colors.Color:
        """Get color for score display based on value.

        Args:
            score: Score value (0-100).

        Returns:
            Color object for the score display.
        """
        if score >= 80:
            return self.SCORE_COLORS["excellent"]
        if score >= 60:
            return self.SCORE_COLORS["good"]
        if score >= 40:
            return self.SCORE_COLORS["fair"]
        return self.SCORE_COLORS["poor"]

    def _color_to_hex(self, color: colors.Color) -> str:
        """Convert ReportLab color to hex string.

        Args:
            color: ReportLab Color object.

        Returns:
            Hex color string without # prefix.
        """
        r = int(color.red * 255)
        g = int(color.green * 255)
        b = int(color.blue * 255)
        return f"{r:02x}{g:02x}{b:02x}"

    def _collect_all_flags(self, analysis_result: AnalysisResult) -> list[BiasFlag]:
        """Collect all bias flags from all detector results.

        Args:
            analysis_result: The analysis result containing detector results.

        Returns:
            List of all bias flags sorted by severity (high first).
        """
        all_flags: list[BiasFlag] = []
        for detector_result in analysis_result.detector_results:
            all_flags.extend(detector_result.flags)

        # Sort by severity (HIGH first, then MEDIUM, then LOW)
        severity_order = {BiasSeverity.HIGH: 0, BiasSeverity.MEDIUM: 1, BiasSeverity.LOW: 2}
        return sorted(all_flags, key=lambda f: severity_order.get(f.severity, 3))

    def _create_flags_table(self, flags: list[BiasFlag]) -> Table:
        """Create a formatted table of bias flags.

        Args:
            flags: List of bias flags to display.

        Returns:
            ReportLab Table object.
        """
        # Table header
        header = ["Severity", "Type", "Phrase", "Explanation", "Suggestion"]
        data = [header]

        # Table rows
        for flag in flags:
            phrase = self._truncate_text(flag.phrase, 30)
            explanation = self._truncate_text(flag.explanation, 50)
            suggestion = flag.suggestion or "-"
            suggestion = self._truncate_text(suggestion, 30)

            row = [
                flag.severity.value.upper(),
                flag.bias_type.value.capitalize(),
                phrase,
                explanation,
                suggestion,
            ]
            data.append(row)

        # Create table with column widths
        col_widths = [2 * cm, 2 * cm, 3 * cm, 5 * cm, 3 * cm]
        table = Table(data, colWidths=col_widths)

        # Style the table
        style_commands: list[Any] = [
            # Header styling
            ("BACKGROUND", (0, 0), (-1, 0), colors.Color(0.2, 0.2, 0.4)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("ALIGN", (0, 0), (-1, 0), "CENTER"),
            # Body styling
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("ALIGN", (0, 1), (1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            # Grid
            ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.black),
            # Alternating row colors
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.Color(0.95, 0.95, 0.98)]),
        ]

        # Color-code severity cells
        for i, flag in enumerate(flags, start=1):
            severity_color = self.SEVERITY_COLORS.get(
                flag.severity, colors.grey
            )
            # Light background version of the severity color
            bg_color = colors.Color(
                0.9 + severity_color.red * 0.1,
                0.9 + severity_color.green * 0.1,
                0.9 + severity_color.blue * 0.1,
            )
            style_commands.append(("BACKGROUND", (0, i), (0, i), bg_color))
            style_commands.append(("TEXTCOLOR", (0, i), (0, i), severity_color))

        table.setStyle(TableStyle(style_commands))
        return table

    def _truncate_text(self, text: str, max_length: int) -> str:
        """Truncate text to maximum length with ellipsis.

        Args:
            text: Text to truncate.
            max_length: Maximum allowed length.

        Returns:
            Truncated text with ellipsis if needed.
        """
        if len(text) <= max_length:
            return text
        return text[: max_length - 3] + "..."
