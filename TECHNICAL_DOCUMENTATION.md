# Technical Documentation

## Architecture Overview

The Apptio Cost Allocation Analyzer is built with a modular, object-oriented architecture designed for maintainability and extensibility.

## Core Components

### 1. ApptioAnalyzer Class

The main class that orchestrates the entire analysis workflow.

**Key Methods:**

- `get_file_path_from_user()`: Interactive file path input with validation
- `read_file()`: Multi-format file reader (Excel/CSV)
- `map_columns()`: Flexible column name mapping
- `clean_data()`: Data cleaning and preparation
- `analyze_flow()`: Core allocation flow analysis
- `generate_mermaid_diagram()`: Diagram generation
- `generate_markdown_report()`: Report generation
- `run()`: Main execution orchestrator

### 2. Column Mapping System

**Purpose**: Handle variations in Apptio export column names

**Implementation**: Dictionary-based mapping with multiple aliases per field

```python
COLUMN_MAPPINGS = {
    'source': ['source', 'source_cost_object', 'from', ...],
    'target': ['target', 'target_cost_object', 'to', ...],
    ...
}
```

**Process**:
1. Convert all column names to lowercase
2. Match against known aliases
3. Create mapping dictionary
4. Validate required columns exist

### 3. Flow Analysis Engine

**Purpose**: Reconstruct allocation flow from flat data

**Key Algorithms**:

#### Stage Detection
```
1. Identify pure source nodes (no incoming allocations)
2. Trace allocations from sources to targets
3. Identify intermediate nodes (both source and target)
4. Build stage hierarchy iteratively
5. Stop when no new stages found or safety limit reached
```

#### Pattern Recognition
- **One-to-Many**: Group allocations by source, count targets
- **Many-to-One**: Group allocations by target, count sources
- **One-to-One**: Identify single source-target pairs
- **Circular**: Detect bidirectional allocations

### 4. Diagram Generation

**Technology**: Mermaid.js flowcharts

**Two Diagram Types**:

1. **High-Level** (`graph LR`): 
   - Horizontal layout
   - Shows all nodes and connections
   - Color-coded by node type
   - Simplified edges (one per source-target pair)

2. **Detailed** (`graph TD`):
   - Vertical layout
   - Includes allocation drivers and percentages
   - Limited to 50 allocations for readability
   - Edge labels with driver and percentage

**Node Styling**:
- Source nodes: Blue (#e1f5ff)
- Intermediate nodes: Yellow (#fff9c4)
- Target nodes: Purple (#f3e5f5)

### 5. Report Generation

**Markdown Structure**:
1. Title and metadata
2. Overview and key metrics
3. Input sources
4. Allocation flow summary
5. Step-by-step explanations
6. Visual diagrams
7. Allocation patterns
8. Final targets
9. Key observations
10. Data quality warnings
11. Glossary

**HTML Generation**:
- Wraps Markdown content in HTML template
- Includes Mermaid CDN for diagram rendering
- Adds professional CSS styling
- Enables browser-based viewing

## Data Flow

```
User Input → File Validation → File Reading → Data Cleaning
    ↓
Column Mapping → Flow Analysis → Pattern Detection
    ↓
Diagram Generation → Report Generation → File Output
```

## Error Handling

### File Operations
- Path validation
- File existence check
- Format validation
- Read permission check
- Sheet selection for Excel

### Data Validation
- Empty file detection
- Required column validation
- Missing value handling
- Data type validation

### Analysis Errors
- Circular reference detection
- Orphaned node identification
- Incomplete allocation warnings

## Logging Strategy

**Log Levels**:
- INFO: Normal operations, progress updates
- WARNING: Data quality issues, non-critical problems
- ERROR: Critical failures, exceptions

**Log Destinations**:
- File: `apptio_analyzer.log` (persistent)
- Console: Real-time feedback to user

## Performance Considerations

### Scalability
- Handles files with thousands of allocations
- Diagram generation limited to 50 edges for readability
- Stage detection has safety limit (20 stages)
- Memory-efficient pandas operations

### Optimization Opportunities
- Parallel processing for large files
- Caching of intermediate results
- Incremental diagram generation
- Database backend for very large models

## Extension Points

### Adding New File Formats

```python
def read_file(self, file_path: Path, sheet_name: Optional[str] = None):
    if file_path.suffix.lower() == '.json':
        df = pd.read_json(file_path)
    # ... existing code
```

### Custom Column Mappings

Edit `COLUMN_MAPPINGS` dictionary to add new aliases:

```python
COLUMN_MAPPINGS = {
    'source': ['source', 'your_custom_name', ...],
    ...
}
```

### Additional Analysis

Add new methods to `ApptioAnalyzer` class:

```python
def analyze_cost_amounts(self, df: pd.DataFrame) -> Dict:
    """Analyze actual cost amounts if available."""
    # Implementation
```

### Custom Report Sections

Extend `generate_markdown_report()`:

```python
# Add new section
lines.append("## 🔢 Cost Analysis")
lines.append("")
lines.append(self._generate_cost_section())
```

## Testing Strategy

### Unit Tests (Recommended)

```python
import unittest
from apptio_analyzer import ApptioAnalyzer

class TestApptioAnalyzer(unittest.TestCase):
    def test_column_mapping(self):
        # Test column mapping logic
        pass
    
    def test_flow_analysis(self):
        # Test flow analysis with known data
        pass
```

### Integration Tests

```python
def test_end_to_end():
    """Test complete workflow with sample data."""
    analyzer = ApptioAnalyzer()
    # Mock user input
    # Run analysis
    # Verify output files
```

### Manual Testing Checklist

- [ ] CSV file input
- [ ] Excel file input (single sheet)
- [ ] Excel file input (multiple sheets)
- [ ] Invalid file path
- [ ] Unsupported file format
- [ ] Missing required columns
- [ ] Empty file
- [ ] Large file (1000+ rows)
- [ ] Circular references
- [ ] Multi-stage allocations

## Dependencies

### Core Dependencies

**pandas** (>= 2.0.0)
- Data manipulation and analysis
- Excel/CSV reading
- Data cleaning operations

**openpyxl** (>= 3.1.0)
- Excel file format support
- Required by pandas for .xlsx files

### Standard Library

- `pathlib`: Modern file path handling
- `logging`: Comprehensive logging
- `datetime`: Timestamps
- `re`: Regular expressions for ID sanitization
- `sys`: System operations and exit codes
- `typing`: Type hints for better code quality

## Code Quality Standards

### Style Guide
- PEP 8 compliant
- Type hints for function signatures
- Comprehensive docstrings
- Meaningful variable names

### Documentation
- Module-level docstring
- Class docstrings
- Method docstrings with Args/Returns/Raises
- Inline comments for complex logic

### Error Messages
- User-friendly error messages
- Technical details in logs
- Actionable suggestions
- Clear formatting

## Security Considerations

### File Operations
- Path validation to prevent directory traversal
- No arbitrary code execution
- Read-only file operations
- Safe file name generation

### Data Privacy
- No external API calls
- No data transmission
- Local processing only
- No sensitive data logging

## Future Architecture Improvements

### Modularization
- Split into multiple modules (reader, analyzer, reporter)
- Separate configuration file
- Plugin architecture for custom analyzers

### Database Integration
- Store analysis results in database
- Enable historical comparisons
- Support for incremental updates

### Web Interface
- Flask/FastAPI backend
- React/Vue frontend
- Real-time analysis progress
- Interactive diagram editing

### API Development
- RESTful API for programmatic access
- Batch processing support
- Webhook notifications
- Cloud deployment ready

---

**Version**: 1.0.0  
**Last Updated**: 2026-06-12  
**Maintainer**: Bob