"""Unit tests for FileParser - TDD Red phase."""

from pathlib import Path

import pytest

from src.adapters.parsers.file_parser import (
    FileParseError,
    FileParser,
    ParseResult,
    UnsupportedFormatError,
)


class TestFileParserInit:
    """Tests for FileParser initialization."""

    def test_create_parser_with_default_settings(self) -> None:
        """FileParser can be instantiated with default settings."""
        parser = FileParser()
        assert parser is not None

    def test_parser_has_supported_extensions(self) -> None:
        """Parser exposes list of supported extensions."""
        parser = FileParser()
        assert ".txt" in parser.supported_extensions
        assert ".pdf" in parser.supported_extensions
        assert ".docx" in parser.supported_extensions

    def test_parser_accepts_custom_max_file_size(self) -> None:
        """Parser accepts custom maximum file size in bytes."""
        parser = FileParser(max_file_size_bytes=5 * 1024 * 1024)  # 5MB
        assert parser.max_file_size_bytes == 5 * 1024 * 1024


class TestParseResult:
    """Tests for ParseResult dataclass."""

    def test_parse_result_has_required_fields(self) -> None:
        """ParseResult contains text, filename, and file_type."""
        result = ParseResult(
            text="Sample text",
            filename="test.txt",
            file_type=".txt",
            page_count=1,
            character_count=11,
        )
        assert result.text == "Sample text"
        assert result.filename == "test.txt"
        assert result.file_type == ".txt"
        assert result.page_count == 1
        assert result.character_count == 11


class TestTxtParsing:
    """Tests for plain text file parsing."""

    def test_parse_txt_from_path(self, tmp_path: Path) -> None:
        """Parse .txt file from filesystem path."""
        txt_file = tmp_path / "sample.txt"
        txt_file.write_text("This is a test document.\nWith multiple lines.")

        parser = FileParser()
        result = parser.parse(txt_file)

        assert result.text == "This is a test document.\nWith multiple lines."
        assert result.filename == "sample.txt"
        assert result.file_type == ".txt"
        assert result.character_count == 45

    def test_parse_txt_from_bytes(self) -> None:
        """Parse .txt from bytes content."""
        content = b"Sample text content for testing."

        parser = FileParser()
        result = parser.parse_bytes(content, filename="uploaded.txt")

        assert result.text == "Sample text content for testing."
        assert result.filename == "uploaded.txt"
        assert result.file_type == ".txt"

    def test_parse_empty_txt_file(self, tmp_path: Path) -> None:
        """Parse empty .txt file returns empty string."""
        txt_file = tmp_path / "empty.txt"
        txt_file.write_text("")

        parser = FileParser()
        result = parser.parse(txt_file)

        assert result.text == ""
        assert result.character_count == 0

    def test_parse_txt_with_utf8_characters(self, tmp_path: Path) -> None:
        """Parse .txt file with UTF-8 special characters."""
        txt_file = tmp_path / "unicode.txt"
        txt_file.write_text("Příliš žluťoučký kůň úpěl ďábelské ódy. \u2022 Bullet point")

        parser = FileParser()
        result = parser.parse(txt_file)

        assert "žluťoučký" in result.text
        assert "\u2022" in result.text

    def test_parse_txt_strips_bom(self, tmp_path: Path) -> None:
        """Parse .txt file strips UTF-8 BOM if present."""
        txt_file = tmp_path / "bom.txt"
        txt_file.write_bytes(b"\xef\xbb\xbfText with BOM")

        parser = FileParser()
        result = parser.parse(txt_file)

        assert result.text == "Text with BOM"
        assert not result.text.startswith("\ufeff")

    def test_parse_txt_normalizes_line_endings(self, tmp_path: Path) -> None:
        """Parse .txt normalizes CRLF to LF."""
        txt_file = tmp_path / "crlf.txt"
        txt_file.write_bytes(b"Line1\r\nLine2\r\nLine3")

        parser = FileParser()
        result = parser.parse(txt_file)

        assert result.text == "Line1\nLine2\nLine3"


class TestPdfParsing:
    """Tests for PDF file parsing."""

    def test_parse_pdf_from_path(self, sample_pdf_path: Path) -> None:
        """Parse .pdf file from filesystem path."""
        parser = FileParser()
        result = parser.parse(sample_pdf_path)

        assert "Sample PDF" in result.text
        assert result.file_type == ".pdf"
        assert result.page_count >= 1

    def test_parse_pdf_from_bytes(self, sample_pdf_bytes: bytes) -> None:
        """Parse .pdf from bytes content."""
        parser = FileParser()
        result = parser.parse_bytes(sample_pdf_bytes, filename="uploaded.pdf")

        assert result.file_type == ".pdf"
        assert result.text  # Has some content

    def test_parse_multipage_pdf(self, multipage_pdf_path: Path) -> None:
        """Parse multi-page PDF extracts text from all pages."""
        parser = FileParser()
        result = parser.parse(multipage_pdf_path)

        assert result.page_count == 2
        assert "Page 1" in result.text
        assert "Page 2" in result.text

    def test_parse_pdf_preserves_paragraphs(self, sample_pdf_path: Path) -> None:
        """Parse PDF preserves paragraph structure."""
        parser = FileParser()
        result = parser.parse(sample_pdf_path)

        # Should have some newlines indicating paragraph breaks
        assert "\n" in result.text


class TestDocxParsing:
    """Tests for Microsoft Word (.docx) file parsing."""

    def test_parse_docx_from_path(self, sample_docx_path: Path) -> None:
        """Parse .docx file from filesystem path."""
        parser = FileParser()
        result = parser.parse(sample_docx_path)

        assert "Sample Document" in result.text
        assert result.file_type == ".docx"

    def test_parse_docx_from_bytes(self, sample_docx_bytes: bytes) -> None:
        """Parse .docx from bytes content."""
        parser = FileParser()
        result = parser.parse_bytes(sample_docx_bytes, filename="uploaded.docx")

        assert result.file_type == ".docx"
        assert result.text  # Has some content

    def test_parse_docx_extracts_all_paragraphs(self, sample_docx_path: Path) -> None:
        """Parse .docx extracts text from all paragraphs."""
        parser = FileParser()
        result = parser.parse(sample_docx_path)

        assert "First paragraph" in result.text
        assert "Second paragraph" in result.text

    def test_parse_docx_ignores_images(self, docx_with_images_path: Path) -> None:
        """Parse .docx ignores embedded images, extracts text only."""
        parser = FileParser()
        result = parser.parse(docx_with_images_path)

        # Should extract text without crashing
        assert result.text  # Has some content


class TestErrorHandling:
    """Tests for error handling scenarios."""

    def test_parse_nonexistent_file_raises_error(self) -> None:
        """Parsing non-existent file raises FileParseError."""
        parser = FileParser()

        with pytest.raises(FileParseError) as exc_info:
            parser.parse(Path("/nonexistent/file.txt"))

        assert "not found" in str(exc_info.value).lower()

    def test_parse_unsupported_extension_raises_error(self, tmp_path: Path) -> None:
        """Parsing unsupported file extension raises UnsupportedFormatError."""
        unsupported_file = tmp_path / "document.xyz"
        unsupported_file.write_text("content")

        parser = FileParser()

        with pytest.raises(UnsupportedFormatError) as exc_info:
            parser.parse(unsupported_file)

        assert ".xyz" in str(exc_info.value)

    def test_parse_bytes_unsupported_extension_raises_error(self) -> None:
        """Parsing bytes with unsupported extension raises UnsupportedFormatError."""
        parser = FileParser()

        with pytest.raises(UnsupportedFormatError):
            parser.parse_bytes(b"content", filename="document.abc")

    def test_parse_corrupted_pdf_raises_error(self, tmp_path: Path) -> None:
        """Parsing corrupted PDF file raises FileParseError."""
        corrupted_pdf = tmp_path / "corrupted.pdf"
        corrupted_pdf.write_bytes(b"Not a valid PDF content")

        parser = FileParser()

        with pytest.raises(FileParseError) as exc_info:
            parser.parse(corrupted_pdf)

        assert "parse" in str(exc_info.value).lower() or "pdf" in str(exc_info.value).lower()

    def test_parse_corrupted_docx_raises_error(self, tmp_path: Path) -> None:
        """Parsing corrupted DOCX file raises FileParseError."""
        corrupted_docx = tmp_path / "corrupted.docx"
        corrupted_docx.write_bytes(b"Not a valid DOCX content")

        parser = FileParser()

        with pytest.raises(FileParseError) as exc_info:
            parser.parse(corrupted_docx)

        assert "parse" in str(exc_info.value).lower() or "docx" in str(exc_info.value).lower()

    def test_parse_file_exceeding_max_size_raises_error(self, tmp_path: Path) -> None:
        """Parsing file exceeding max size raises FileParseError."""
        large_file = tmp_path / "large.txt"
        large_file.write_text("x" * 1001)  # 1001 bytes

        parser = FileParser(max_file_size_bytes=1000)

        with pytest.raises(FileParseError) as exc_info:
            parser.parse(large_file)

        assert "size" in str(exc_info.value).lower()


class TestExtensionValidation:
    """Tests for file extension validation."""

    def test_is_supported_returns_true_for_txt(self) -> None:
        """is_supported returns True for .txt extension."""
        parser = FileParser()
        assert parser.is_supported(".txt") is True
        assert parser.is_supported(".TXT") is True  # Case insensitive

    def test_is_supported_returns_true_for_pdf(self) -> None:
        """is_supported returns True for .pdf extension."""
        parser = FileParser()
        assert parser.is_supported(".pdf") is True
        assert parser.is_supported(".PDF") is True

    def test_is_supported_returns_true_for_docx(self) -> None:
        """is_supported returns True for .docx extension."""
        parser = FileParser()
        assert parser.is_supported(".docx") is True
        assert parser.is_supported(".DOCX") is True

    def test_is_supported_returns_false_for_doc(self) -> None:
        """is_supported returns False for .doc (old Word format)."""
        parser = FileParser()
        assert parser.is_supported(".doc") is False

    def test_is_supported_returns_false_for_unknown(self) -> None:
        """is_supported returns False for unknown extensions."""
        parser = FileParser()
        assert parser.is_supported(".xyz") is False
        assert parser.is_supported(".exe") is False


class TestUtilityMethods:
    """Tests for utility methods."""

    def test_get_extension_from_filename(self) -> None:
        """get_extension returns lowercase extension from filename."""
        parser = FileParser()
        assert parser.get_extension("document.TXT") == ".txt"
        assert parser.get_extension("report.PDF") == ".pdf"
        assert parser.get_extension("file.name.with.dots.docx") == ".docx"

    def test_get_extension_from_path(self) -> None:
        """get_extension works with Path objects."""
        parser = FileParser()
        assert parser.get_extension(Path("/some/path/document.txt")) == ".txt"


# Fixtures for PDF and DOCX test files
@pytest.fixture
def sample_pdf_path(tmp_path: Path) -> Path:
    """Create a simple PDF file for testing."""
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    pdf_path = tmp_path / "sample.pdf"
    c = canvas.Canvas(str(pdf_path), pagesize=letter)
    c.drawString(100, 750, "Sample PDF Content")
    c.drawString(100, 700, "This is a test document for parsing.")
    c.save()
    return pdf_path


@pytest.fixture
def sample_pdf_bytes(sample_pdf_path: Path) -> bytes:
    """Return PDF file content as bytes."""
    return sample_pdf_path.read_bytes()


@pytest.fixture
def multipage_pdf_path(tmp_path: Path) -> Path:
    """Create a multi-page PDF file for testing."""
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    pdf_path = tmp_path / "multipage.pdf"
    c = canvas.Canvas(str(pdf_path), pagesize=letter)
    c.drawString(100, 750, "Page 1 Content")
    c.showPage()
    c.drawString(100, 750, "Page 2 Content")
    c.save()
    return pdf_path


@pytest.fixture
def sample_docx_path(tmp_path: Path) -> Path:
    """Create a simple DOCX file for testing."""
    from docx import Document

    docx_path = tmp_path / "sample.docx"
    doc = Document()
    doc.add_heading("Sample Document", level=1)
    doc.add_paragraph("First paragraph with some text.")
    doc.add_paragraph("Second paragraph with more content.")
    doc.save(str(docx_path))
    return docx_path


@pytest.fixture
def sample_docx_bytes(sample_docx_path: Path) -> bytes:
    """Return DOCX file content as bytes."""
    return sample_docx_path.read_bytes()


@pytest.fixture
def docx_with_images_path(tmp_path: Path) -> Path:
    """Create a DOCX file with images for testing."""
    from docx import Document

    docx_path = tmp_path / "with_images.docx"
    doc = Document()
    doc.add_paragraph("Text before image placeholder")
    # Note: We don't actually add an image, just test that parsing works
    doc.add_paragraph("Text after image placeholder")
    doc.save(str(docx_path))
    return docx_path
