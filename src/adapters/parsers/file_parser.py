"""File parser for extracting text from various document formats.

Supports .txt, .pdf, and .docx files with consistent error handling.
"""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from pypdf import PdfReader
from pypdf.errors import PdfReadError


class FileParseError(Exception):
    """Raised when a file cannot be parsed."""

    pass


class UnsupportedFormatError(Exception):
    """Raised when file format is not supported."""

    pass


@dataclass(frozen=True)
class ParseResult:
    """Result of parsing a document.

    Attributes:
        text: Extracted text content.
        filename: Original filename.
        file_type: File extension (e.g., '.txt').
        page_count: Number of pages (1 for txt).
        character_count: Number of characters in text.
    """

    text: str
    filename: str
    file_type: str
    page_count: int
    character_count: int


class FileParser:
    """Parser for extracting text from .txt, .pdf, and .docx files.

    Provides a unified interface for text extraction with consistent
    error handling and result format.

    Example:
        parser = FileParser()
        result = parser.parse(Path("document.pdf"))
        print(result.text)
    """

    SUPPORTED_EXTENSIONS = frozenset([".txt", ".pdf", ".docx"])
    DEFAULT_MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

    def __init__(self, max_file_size_bytes: int | None = None) -> None:
        """Initialize FileParser.

        Args:
            max_file_size_bytes: Maximum allowed file size in bytes.
                                 Defaults to 10MB.
        """
        self._max_file_size_bytes = max_file_size_bytes or self.DEFAULT_MAX_FILE_SIZE

    @property
    def supported_extensions(self) -> frozenset[str]:
        """Return set of supported file extensions."""
        return self.SUPPORTED_EXTENSIONS

    @property
    def max_file_size_bytes(self) -> int:
        """Return maximum file size in bytes."""
        return self._max_file_size_bytes

    def is_supported(self, extension: str) -> bool:
        """Check if file extension is supported.

        Args:
            extension: File extension (with or without dot).

        Returns:
            True if extension is supported, False otherwise.
        """
        ext = extension.lower()
        if not ext.startswith("."):
            ext = f".{ext}"
        return ext in self.SUPPORTED_EXTENSIONS

    def get_extension(self, file_path: str | Path) -> str:
        """Get lowercase extension from filename or path.

        Args:
            file_path: Filename or Path object.

        Returns:
            Lowercase file extension including dot.
        """
        if isinstance(file_path, str):
            file_path = Path(file_path)
        return file_path.suffix.lower()

    def parse(self, file_path: Path) -> ParseResult:
        """Parse a file and extract its text content.

        Args:
            file_path: Path to the file to parse.

        Returns:
            ParseResult with extracted text and metadata.

        Raises:
            FileParseError: If file not found or cannot be parsed.
            UnsupportedFormatError: If file format is not supported.
        """
        if not file_path.exists():
            raise FileParseError(f"File not found: {file_path}")

        extension = self.get_extension(file_path)
        if not self.is_supported(extension):
            raise UnsupportedFormatError(
                f"Unsupported file format: {extension}. "
                f"Supported formats: {', '.join(sorted(self.SUPPORTED_EXTENSIONS))}"
            )

        # Check file size
        file_size = file_path.stat().st_size
        if file_size > self._max_file_size_bytes:
            raise FileParseError(
                f"File size ({file_size} bytes) exceeds maximum allowed "
                f"({self._max_file_size_bytes} bytes)"
            )

        # Read and parse based on extension
        content = file_path.read_bytes()
        return self._parse_content(content, file_path.name, extension)

    def parse_bytes(self, content: bytes, filename: str) -> ParseResult:
        """Parse file content from bytes.

        Args:
            content: File content as bytes.
            filename: Original filename (used to determine format).

        Returns:
            ParseResult with extracted text and metadata.

        Raises:
            FileParseError: If content cannot be parsed.
            UnsupportedFormatError: If file format is not supported.
        """
        extension = self.get_extension(filename)
        if not self.is_supported(extension):
            raise UnsupportedFormatError(
                f"Unsupported file format: {extension}. "
                f"Supported formats: {', '.join(sorted(self.SUPPORTED_EXTENSIONS))}"
            )

        return self._parse_content(content, filename, extension)

    def _parse_content(
        self, content: bytes, filename: str, extension: str
    ) -> ParseResult:
        """Parse content based on file extension.

        Args:
            content: File content as bytes.
            filename: Original filename.
            extension: File extension (lowercase with dot).

        Returns:
            ParseResult with extracted text and metadata.
        """
        if extension == ".txt":
            return self._parse_txt(content, filename)
        elif extension == ".pdf":
            return self._parse_pdf(content, filename)
        elif extension == ".docx":
            return self._parse_docx(content, filename)
        else:
            # Should not reach here due to earlier validation
            raise UnsupportedFormatError(f"Unsupported format: {extension}")

    def _parse_txt(self, content: bytes, filename: str) -> ParseResult:
        """Parse plain text file.

        Args:
            content: File content as bytes.
            filename: Original filename.

        Returns:
            ParseResult with text content.
        """
        # Decode with UTF-8, handling BOM
        text = content.decode("utf-8-sig")

        # Normalize line endings (CRLF -> LF)
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        return ParseResult(
            text=text,
            filename=filename,
            file_type=".txt",
            page_count=1,
            character_count=len(text),
        )

    def _parse_pdf(self, content: bytes, filename: str) -> ParseResult:
        """Parse PDF file.

        Args:
            content: PDF file content as bytes.
            filename: Original filename.

        Returns:
            ParseResult with extracted text.

        Raises:
            FileParseError: If PDF cannot be parsed.
        """
        try:
            reader = PdfReader(BytesIO(content))
            pages_text: list[str] = []

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)

            text = "\n".join(pages_text)
            page_count = len(reader.pages)

            return ParseResult(
                text=text,
                filename=filename,
                file_type=".pdf",
                page_count=page_count,
                character_count=len(text),
            )
        except PdfReadError as e:
            raise FileParseError(f"Failed to parse PDF file: {e}") from e
        except Exception as e:
            raise FileParseError(f"Failed to parse PDF file: {e}") from e

    def _parse_docx(self, content: bytes, filename: str) -> ParseResult:
        """Parse Microsoft Word (.docx) file.

        Args:
            content: DOCX file content as bytes.
            filename: Original filename.

        Returns:
            ParseResult with extracted text.

        Raises:
            FileParseError: If DOCX cannot be parsed.
        """
        try:
            doc = Document(BytesIO(content))
            paragraphs_text: list[str] = []

            for paragraph in doc.paragraphs:
                if paragraph.text:
                    paragraphs_text.append(paragraph.text)

            text = "\n".join(paragraphs_text)

            return ParseResult(
                text=text,
                filename=filename,
                file_type=".docx",
                page_count=1,  # DOCX doesn't have explicit pages
                character_count=len(text),
            )
        except PackageNotFoundError as e:
            raise FileParseError(f"Failed to parse DOCX file: {e}") from e
        except Exception as e:
            raise FileParseError(f"Failed to parse DOCX file: {e}") from e
