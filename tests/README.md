# Garrulus Dataset Organiser

This directory contains comprehensive tests for the Garrulus Dataset Organiser project.

## Test Structure

```
tests/
├── conftest.py                    # Pytest configuration and fixtures
├── cli/
│   └── test_cli_main.py          # CLI command tests
└── parsers/
    ├── test_jpeg_parser.py       # JPEG parser tests
    └── test_tiff_parser.py       # TIFF parser tests
```

## Running Tests

### Basic Test Execution
```bash
# Run all tests
python3 -m pytest tests/

# Run with verbose output
python3 -m pytest tests/ -v

# Run with short traceback
python3 -m pytest tests/ --tb=short
```

### Test Coverage
```bash
# Run tests with coverage report
python3 -m pytest tests/ --cov=. --cov-report=term-missing

# Generate HTML coverage report
python3 -m pytest tests/ --cov=. --cov-report=html
```

### Running Specific Tests
```bash
# Run only CLI tests
python3 -m pytest tests/cli/

# Run only parser tests
python3 -m pytest tests/parsers/

# Run a specific test file
python3 -m pytest tests/cli/test_cli_main.py

# Run a specific test function
python3 -m pytest tests/cli/test_cli_main.py::test_cli_with_valid_jpeg
```

## Test Fixtures

### `clean_test_db`
- **Scope**: Function-level
- **Purpose**: Ensures each test starts with a clean database
- **Action**: Removes `image_db.db` before and after each test

### `test_files_dir`
- **Scope**: Function-level
- **Purpose**: Provides path to test files directory
- **Returns**: Path to `test_files/` directory

## Test Files

### CLI Tests (`tests/cli/test_cli_main.py`)
Tests the command-line interface functionality:

- **`test_cli_with_valid_jpeg`**: Tests adding a valid JPEG file
- **`test_cli_with_invalid_file`**: Tests handling of non-existent files
- **`test_cli_with_unsupported_extension`**: Tests handling of unsupported file types
- **`test_cli_with_corrupted_file`**: Tests handling of corrupted files
- **`test_cli_parse_valid_jpeg`**: Tests metadata parsing from JPEG
- **`test_cli_parse_invalid_file`**: Tests parsing non-existent files
- **`test_cli_parse_unsupported_extension`**: Tests parsing unsupported file types

### JPEG Parser Tests (`tests/parsers/test_jpeg_parser.py`)
Tests the JPEG metadata parser:

- **`test_jpeg_parser_extracts_exif_fields`**: Tests EXIF field extraction
- **`test_jpeg_parser_with_invalid_file`**: Tests handling of non-existent files
- **`test_jpeg_parser_with_no_exif`**: Tests files without EXIF data
- **`test_jpeg_parser_with_corrupted_file`**: Tests corrupted JPEG files
- **`test_jpeg_parser_metadata_structure`**: Tests metadata structure validation

### TIFF Parser Tests (`tests/parsers/test_tiff_parser.py`)
Tests the TIFF metadata parser:

- **`test_tiff_parser_basic_fields`**: Tests basic TIFF field extraction
- **`test_tiff_parser_with_invalid_file`**: Tests handling of non-existent files
- **`test_tiff_parser_with_professional_tiff`**: Tests professional multispectral TIFF
- **`test_tiff_parser_metadata_structure`**: Tests metadata structure validation

## Test Data

Tests use files from the `test_files/` directory:

- `sample_with_exif.jpg`: JPEG with EXIF metadata
- `sample_without_exif.jpg`: JPEG without EXIF data
- `sample_corrupted.jpg`: Corrupted JPEG file
- `sample.tiff`: Basic TIFF file
- `IMG_241017_081047_0000_GRE.TIF`: Professional multispectral TIFF
- `sample_with_exif.txt`: Text file (for unsupported extension tests)