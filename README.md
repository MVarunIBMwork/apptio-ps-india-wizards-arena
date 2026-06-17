# Apptio Cost Allocation Analyzer

A production-ready Python tool that analyzes Apptio cost allocation exports and generates business-friendly documentation explaining the allocation model flow in simple, non-technical language.

## 🎯 Features

- **Interactive File Input**: Prompts user for file path with validation
- **Multi-Format Support**: Reads both Excel (.xlsx) and CSV files
- **Flexible Column Mapping**: Automatically detects column names even if they vary
- **Flow Reconstruction**: Analyzes and reconstructs end-to-end allocation flows
- **Multi-Stage Detection**: Identifies allocation stages and dependencies
- **Pattern Recognition**: Detects one-to-many, many-to-one, and circular allocations
- **Visual Diagrams**: Generates Mermaid flowcharts (high-level and detailed)
- **Business-Friendly Output**: Creates readable Markdown and HTML reports
- **Data Quality Checks**: Identifies and reports data issues
- **Comprehensive Logging**: Tracks all operations for troubleshooting

## 📋 Requirements

- Python 3.8 or higher
- pandas >= 2.0.0
- openpyxl >= 3.1.0 (for Excel support)

## 🚀 Installation

### Step 1: Clone or Download

Download the `apptio_analyzer` folder to your local system.

### Step 2: Install Python Dependencies

Open a terminal/command prompt and navigate to the `apptio_analyzer` directory:

```bash
cd apptio_analyzer
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install pandas>=2.0.0 openpyxl>=3.1.0
```

### Step 3: (Optional) Create Sample Excel File

If you want to test with the sample Excel file:

```bash
python create_sample_excel.py
```

This will create `sample_data/sample_apptio_export.xlsx` from the CSV sample.

## 📖 Usage

### Basic Usage

Run the analyzer:

```bash
python apptio_analyzer.py
```

The script will:
1. Prompt you to enter the full path to your Apptio export file
2. Validate the file exists and is a supported format (.xlsx or .csv)
3. For Excel files, ask which sheet to analyze (or use the first sheet)
4. Analyze the allocation flow
5. Generate reports in the `output/` directory

### Example Session

```
======================================================================
  APPTIO COST ALLOCATION ANALYZER
======================================================================

Supported file formats: .xlsx (Excel), .csv (CSV)
----------------------------------------------------------------------

Enter the full path to the Apptio allocation file: sample_data/sample_apptio_export.csv

✓ File found: sample_apptio_export.csv

📖 Reading file...
✓ Loaded 30 rows and 7 columns

🧹 Cleaning data...

🗺️  Mapping columns...
✓ Mapped 6 columns successfully

🔍 Analyzing allocation flow...

📝 Generating reports...
✓ Report saved: output/allocation_analysis_20260612_123045.md
✓ Report saved: output/allocation_analysis_20260612_123045.html

======================================================================
  ✅ ANALYSIS COMPLETE
======================================================================

📊 Analysis Summary:
   - Total nodes analyzed: 20
   - Total allocations: 30
   - Allocation stages: 3

📁 Output files:
   - Markdown: output/allocation_analysis_20260612_123045.md
   - HTML: output/allocation_analysis_20260612_123045.html

======================================================================
```

### Using Sample Data

Test the analyzer with the provided sample data:

```bash
# For CSV
python apptio_analyzer.py
# When prompted, enter: sample_data/sample_apptio_export.csv

# For Excel (after creating it)
python apptio_analyzer.py
# When prompted, enter: sample_data/sample_apptio_export.xlsx
```

## 📁 Project Structure

```
apptio_analyzer/
├── apptio_analyzer.py          # Main script
├── requirements.txt             # Python dependencies
├── create_sample_excel.py      # Helper to create sample Excel file
├── README.md                    # This file
├── sample_data/                 # Sample input files
│   ├── sample_apptio_export.csv
│   ├── sample_apptio_export.xlsx
│   └── SAMPLE_OUTPUT.md         # Example output
└── output/                      # Generated reports (created automatically)
    ├── allocation_analysis_YYYYMMDD_HHMMSS.md
    └── allocation_analysis_YYYYMMDD_HHMMSS.html
```

## 🔧 Configuration

### Column Mapping

The script automatically detects columns, but you can customize the mapping by editing the `COLUMN_MAPPINGS` dictionary at the top of `apptio_analyzer.py`:

```python
COLUMN_MAPPINGS = {
    'source': ['source', 'source_cost_object', 'from', 'source_node', 'source_pool'],
    'target': ['target', 'target_cost_object', 'to', 'target_node', 'destination'],
    'rule': ['rule', 'allocation_rule', 'rule_name', 'allocation_method'],
    'driver': ['driver', 'allocation_driver', 'driver_name', 'basis'],
    'percentage': ['percentage', 'percent', 'allocation_percentage', 'pct', '%'],
    'weight': ['weight', 'allocation_weight', 'weighting'],
    'step': ['step', 'transformation_step', 'stage', 'sequence', 'order'],
    'mapping': ['mapping', 'intermediate', 'mapping_object', 'intermediate_object'],
    'amount': ['amount', 'cost', 'value', 'allocation_amount'],
    'description': ['description', 'desc', 'notes', 'comment']
}
```

Add your column name variations to the appropriate list.

## 📊 Input File Format

### Required Columns

Your Apptio export must contain at least:
- **Source** column (source cost object)
- **Target** column (target cost object)

### Optional Columns

The analyzer can use these additional columns if present:
- **Allocation Rule**: The allocation method name
- **Driver**: The allocation driver/basis
- **Percentage**: Allocation percentage
- **Weight**: Allocation weight
- **Step**: Transformation step or stage number
- **Amount**: Allocation amount
- **Description**: Notes or comments

### Example Input Format

| Source | Target | Allocation Rule | Driver | Percentage | Step | Description |
|--------|--------|----------------|--------|------------|------|-------------|
| IT Infrastructure | Application Hosting | Direct Allocation | Server Count | 100 | 1 | Allocate infrastructure costs |
| Application Hosting | ERP System | Usage Based | CPU Hours | 45 | 2 | Allocate hosting to ERP |
| Application Hosting | CRM System | Usage Based | CPU Hours | 35 | 2 | Allocate hosting to CRM |

## 📄 Output Reports

### Markdown Report (.md)

A comprehensive report containing:
- **Overview**: Key metrics and summary
- **Input Sources**: Starting cost pools
- **Allocation Flow Summary**: Stage-by-stage breakdown
- **Step-by-Step Logic**: Plain English explanations
- **Flow Diagrams**: Mermaid flowcharts (high-level and detailed)
- **Allocation Patterns**: One-to-many, many-to-one, circular references
- **Final Targets**: End destinations for costs
- **Key Observations**: Insights about the model
- **Data Quality Warnings**: Issues detected in the data

### HTML Report (.html)

An interactive HTML version with:
- Embedded Mermaid diagrams that render in the browser
- Professional styling
- Easy sharing with stakeholders

## 🎨 Viewing Diagrams

### In Markdown

Mermaid diagrams in the Markdown report can be viewed in:
- **VS Code**: Install the "Markdown Preview Mermaid Support" extension
- **GitHub**: Renders Mermaid automatically
- **Obsidian**: Native Mermaid support
- **Typora**: Native Mermaid support

### In HTML

Open the HTML file in any web browser. Diagrams render automatically using the Mermaid CDN.

## 🔍 Understanding the Analysis

### Node Types

- **Source Nodes**: Cost pools that originate costs (no incoming allocations)
- **Intermediate Nodes**: Objects that receive and then allocate costs further
- **Target Nodes**: Final destinations (no outgoing allocations)

### Allocation Stages

The analyzer detects multi-stage flows:
1. **Stage 1**: Direct allocations from source pools
2. **Stage 2**: Allocations from intermediate objects
3. **Stage 3+**: Further downstream allocations

### Allocation Patterns

- **One-to-Many**: One source splits costs to multiple targets
- **Many-to-One**: Multiple sources allocate to one target
- **One-to-One**: Direct allocation between two objects
- **Circular**: Potential circular reference (warning)

## ⚠️ Troubleshooting

### "File not found" Error

- Ensure the file path is correct
- Use forward slashes (/) or double backslashes (\\\\) in Windows paths
- Remove quotes if you copied the path from File Explorer

### "Missing required columns" Error

- Check that your file has 'Source' and 'Target' columns (or similar)
- Update the `COLUMN_MAPPINGS` in the script to match your column names

### "Failed to read file" Error

- Ensure the file is not open in Excel
- Check file permissions
- Verify the file is not corrupted

### Empty or Incorrect Output

- Check the log file `apptio_analyzer.log` for details
- Ensure your data has valid source and target values
- Review data quality warnings in the output report

## 📝 Logging

The script creates a log file `apptio_analyzer.log` in the current directory with detailed information about:
- File operations
- Column mapping
- Data processing
- Errors and warnings

Check this file if you encounter issues.

## 🤝 Support

For issues or questions:
1. Check the log file for error details
2. Review the sample data format
3. Verify your column names match the expected format
4. Ensure all required dependencies are installed

## 📜 License

This tool is provided as-is for analyzing Apptio cost allocation data.

## 🔄 Version History

### v1.0.0 (2026-06-12)
- Initial release
- Interactive file input
- Excel and CSV support
- Automatic column mapping
- Multi-stage flow detection
- Mermaid diagram generation
- Markdown and HTML output
- Comprehensive error handling
- Data quality warnings

## 🚀 Future Enhancements

Potential future features:
- Support for additional file formats (JSON, XML)
- Advanced circular reference detection
- Cost amount aggregation and validation
- Comparison between multiple allocation models
- Export to PowerPoint
- Interactive web dashboard
- API integration with Apptio

---

**Made with ❤️ for better cost allocation transparency**