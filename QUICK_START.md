# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies

```bash
cd apptio_analyzer
pip install -r requirements.txt
```

### Step 2: Run the Analyzer

```bash
python apptio_analyzer.py
```

### Step 3: Enter Your File Path

When prompted, enter the full path to your Apptio export file:

```
Enter the full path to the Apptio allocation file: C:/Users/YourName/Documents/apptio_export.xlsx
```

Or test with the sample data:

```
Enter the full path to the Apptio allocation file: sample_data/sample_apptio_export.csv
```

## 📊 What You'll Get

The analyzer will create two files in the `output/` folder:

1. **Markdown Report** (.md) - Detailed analysis with diagrams
2. **HTML Report** (.html) - Interactive version for sharing

## 💡 Tips

- **Windows paths**: Use forward slashes `/` or double backslashes `\\`
- **Spaces in path**: No need to add quotes, just paste the path
- **Excel files**: The script will ask which sheet to use
- **CSV files**: Works directly, no sheet selection needed

## 📖 Need More Help?

See the full [README.md](README.md) for:
- Detailed installation instructions
- Configuration options
- Troubleshooting guide
- Understanding the output

## 🎯 Example Output

Your report will include:
- ✅ Overview of your allocation model
- ✅ Source cost pools identified
- ✅ Step-by-step allocation flow in plain English
- ✅ Visual flow diagrams (Mermaid)
- ✅ Allocation patterns and insights
- ✅ Data quality warnings

---

**Ready to analyze? Run `python apptio_analyzer.py` now!**