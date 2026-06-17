#!/usr/bin/env python3
"""
Apptio Cost Allocation Analyzer

A production-ready tool to analyze Apptio cost allocation exports and generate
business-friendly documentation explaining the allocation model flow.

Author: Bob
Version: 1.0.0
"""

import pandas as pd
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Set
from datetime import datetime
import sys
import re

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('apptio_analyzer.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION: Column Mapping
# ============================================================================
# Customize these mappings to match your Apptio export column names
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


class ApptioAnalyzer:
    """Main class for analyzing Apptio cost allocation data."""
    
    def __init__(self):
        """Initialize the analyzer."""
        self.df: Optional[pd.DataFrame] = None
        self.column_map: Dict[str, str] = {}
        self.flow_data: Dict = {}
        self.warnings: List[str] = []
        
    def get_file_path_from_user(self) -> Path:
        """
        Interactively prompt user for file path and validate it.
        
        Returns:
            Path: Validated file path
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file type is not supported
        """
        print("\n" + "="*70)
        print("  APPTIO COST ALLOCATION ANALYZER")
        print("="*70)
        print("\nSupported file formats: .xlsx (Excel), .csv (CSV)")
        print("-"*70)
        
        while True:
            file_path_str = input("\nEnter the full path to the Apptio allocation file: ").strip()
            
            # Remove quotes if user wrapped path in quotes
            file_path_str = file_path_str.strip('"').strip("'")
            
            if not file_path_str:
                print("❌ Error: File path cannot be empty. Please try again.")
                continue
                
            file_path = Path(file_path_str)
            
            # Validate file exists
            if not file_path.exists():
                print(f"❌ Error: File not found at '{file_path}'")
                print("   Please check the path and try again.")
                retry = input("   Try again? (y/n): ").strip().lower()
                if retry != 'y':
                    raise FileNotFoundError(f"File not found: {file_path}")
                continue
            
            # Validate file type
            if file_path.suffix.lower() not in ['.xlsx', '.csv']:
                print(f"❌ Error: Unsupported file type '{file_path.suffix}'")
                print("   Only .xlsx and .csv files are supported.")
                retry = input("   Try again? (y/n): ").strip().lower()
                if retry != 'y':
                    raise ValueError(f"Unsupported file type: {file_path.suffix}")
                continue
            
            print(f"✓ File found: {file_path.name}")
            logger.info(f"File selected: {file_path}")
            return file_path
    
    def read_file(self, file_path: Path, sheet_name: Optional[str] = None) -> pd.DataFrame:
        """
        Read data from Excel or CSV file.
        
        Args:
            file_path: Path to the file
            sheet_name: Sheet name for Excel files (optional)
            
        Returns:
            DataFrame containing the data
            
        Raises:
            ValueError: If file cannot be read or is empty
        """
        logger.info(f"Reading file: {file_path}")
        
        try:
            if file_path.suffix.lower() == '.xlsx':
                # Handle Excel files
                if sheet_name is None:
                    # Try to detect available sheets
                    xl_file = pd.ExcelFile(file_path)
                    available_sheets = xl_file.sheet_names
                    
                    if len(available_sheets) == 1:
                        sheet_name = available_sheets[0]
                        print(f"✓ Using sheet: '{sheet_name}'")
                    else:
                        print(f"\nAvailable sheets: {', '.join(available_sheets)}")
                        sheet_name = input("Enter sheet name (or press Enter for first sheet): ").strip()
                        if not sheet_name:
                            sheet_name = available_sheets[0]
                            print(f"✓ Using first sheet: '{sheet_name}'")
                
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                logger.info(f"Read Excel sheet '{sheet_name}' with {len(df)} rows")
                
            else:  # CSV
                df = pd.read_csv(file_path)
                logger.info(f"Read CSV file with {len(df)} rows")
            
            # Validate data
            if df.empty:
                raise ValueError("The file contains no data")
            
            print(f"✓ Loaded {len(df)} rows and {len(df.columns)} columns")
            logger.info(f"Columns found: {list(df.columns)}")
            
            return df
            
        except Exception as e:
            logger.error(f"Error reading file: {str(e)}")
            raise ValueError(f"Failed to read file: {str(e)}")
    
    def map_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Map actual column names to standardized field names.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Dictionary mapping standard names to actual column names
        """
        logger.info("Mapping columns...")
        column_map = {}
        actual_columns = [col.lower().strip() for col in df.columns]
        
        for standard_name, possible_names in COLUMN_MAPPINGS.items():
            for possible_name in possible_names:
                if possible_name.lower() in actual_columns:
                    idx = actual_columns.index(possible_name.lower())
                    column_map[standard_name] = df.columns[idx]
                    logger.info(f"Mapped '{standard_name}' -> '{df.columns[idx]}'")
                    break
        
        # Validate required columns
        required = ['source', 'target']
        missing = [col for col in required if col not in column_map]
        
        if missing:
            available = ', '.join(df.columns)
            raise ValueError(
                f"Missing required columns: {', '.join(missing)}\n"
                f"Available columns: {available}\n"
                f"Please ensure your file has source and target cost object columns."
            )
        
        print(f"✓ Mapped {len(column_map)} columns successfully")
        return column_map
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and prepare data for analysis.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        logger.info("Cleaning data...")
        
        # Remove completely empty rows
        df = df.dropna(how='all')
        
        # Strip whitespace from string columns
        for col in df.select_dtypes(include=['object']).columns:
            df[col] = df[col].astype(str).str.strip()
        
        # Replace 'nan' strings with actual NaN
        df = df.replace('nan', pd.NA)
        
        logger.info(f"Data cleaned: {len(df)} rows remaining")
        return df
    
    def analyze_flow(self, df: pd.DataFrame, column_map: Dict[str, str]) -> Dict:
        """
        Analyze the allocation flow and extract key information.
        
        Args:
            df: Input DataFrame
            column_map: Column mapping dictionary
            
        Returns:
            Dictionary containing flow analysis results
        """
        logger.info("Analyzing allocation flow...")
        
        source_col = column_map['source']
        target_col = column_map['target']
        
        # Extract unique nodes
        sources = set(df[source_col].dropna().unique())
        targets = set(df[target_col].dropna().unique())
        all_nodes = sources.union(targets)
        
        # Identify node types
        source_only = sources - targets  # Pure sources (no incoming allocations)
        target_only = targets - sources  # Pure targets (no outgoing allocations)
        intermediate = sources.intersection(targets)  # Both source and target
        
        # Build allocation relationships
        allocations = []
        for idx, row in df.iterrows():
            source = row[source_col]
            target = row[target_col]
            
            if pd.isna(source) or pd.isna(target):
                self.warnings.append(f"Row {idx+2}: Missing source or target")
                continue
            
            allocation = {
                'source': source,
                'target': target,
                'row': idx + 2  # Excel row number (1-indexed + header)
            }
            
            # Add optional fields if available
            for field in ['rule', 'driver', 'percentage', 'weight', 'step', 'amount', 'description']:
                if field in column_map:
                    allocation[field] = row[column_map[field]]
            
            allocations.append(allocation)
        
        # Detect allocation stages/levels
        stages = self._detect_stages(allocations, source_only, target_only)
        
        # Identify allocation patterns
        patterns = self._identify_patterns(allocations)
        
        flow_data = {
            'total_nodes': len(all_nodes),
            'source_nodes': sorted(source_only),
            'target_nodes': sorted(target_only),
            'intermediate_nodes': sorted(intermediate),
            'total_allocations': len(allocations),
            'allocations': allocations,
            'stages': stages,
            'patterns': patterns
        }
        
        logger.info(f"Flow analysis complete: {len(all_nodes)} nodes, {len(allocations)} allocations")
        return flow_data
    
    def _detect_stages(self, allocations: List[Dict], sources: Set, targets: Set) -> List[Dict]:
        """
        Detect allocation stages/levels in the flow.
        
        Args:
            allocations: List of allocation dictionaries
            sources: Set of source-only nodes
            targets: Set of target-only nodes
            
        Returns:
            List of stage dictionaries
        """
        stages = []
        processed = set()
        current_sources = sources.copy()
        stage_num = 1
        
        while current_sources and stage_num < 20:  # Safety limit
            # Find allocations from current sources
            stage_allocations = [
                a for a in allocations 
                if a['source'] in current_sources and a['source'] not in processed
            ]
            
            if not stage_allocations:
                break
            
            stage_targets = set(a['target'] for a in stage_allocations)
            
            stages.append({
                'stage': stage_num,
                'sources': sorted(current_sources),
                'targets': sorted(stage_targets),
                'allocation_count': len(stage_allocations)
            })
            
            processed.update(current_sources)
            current_sources = stage_targets - targets  # Next sources are current targets (excluding final targets)
            stage_num += 1
        
        return stages
    
    def _identify_patterns(self, allocations: List[Dict]) -> Dict:
        """
        Identify common allocation patterns.
        
        Args:
            allocations: List of allocation dictionaries
            
        Returns:
            Dictionary of identified patterns
        """
        patterns = {
            'one_to_many': [],  # One source to multiple targets
            'many_to_one': [],  # Multiple sources to one target
            'one_to_one': [],   # Direct one-to-one allocations
            'circular': []      # Potential circular references
        }
        
        # Group by source
        by_source = {}
        for alloc in allocations:
            source = alloc['source']
            if source not in by_source:
                by_source[source] = []
            by_source[source].append(alloc['target'])
        
        # Group by target
        by_target = {}
        for alloc in allocations:
            target = alloc['target']
            if target not in by_target:
                by_target[target] = []
            by_target[target].append(alloc['source'])
        
        # Identify patterns
        for source, targets in by_source.items():
            if len(targets) > 1:
                patterns['one_to_many'].append({
                    'source': source,
                    'target_count': len(targets),
                    'targets': targets
                })
            elif len(targets) == 1:
                if len(by_target.get(targets[0], [])) == 1:
                    patterns['one_to_one'].append({
                        'source': source,
                        'target': targets[0]
                    })
        
        for target, sources in by_target.items():
            if len(sources) > 1:
                patterns['many_to_one'].append({
                    'target': target,
                    'source_count': len(sources),
                    'sources': sources
                })
        
        # Check for circular references
        for alloc in allocations:
            reverse = [a for a in allocations if a['source'] == alloc['target'] and a['target'] == alloc['source']]
            if reverse:
                patterns['circular'].append({
                    'node1': alloc['source'],
                    'node2': alloc['target']
                })
        
        return patterns
    
    def generate_mermaid_diagram(self, flow_data: Dict, detailed: bool = False) -> str:
        """
        Generate Mermaid flowchart diagram.
        
        Args:
            flow_data: Flow analysis data
            detailed: If True, include all details; if False, create high-level view
            
        Returns:
            Mermaid diagram as string
        """
        if detailed:
            return self._generate_detailed_diagram(flow_data)
        else:
            return self._generate_highlevel_diagram(flow_data)
    
    def _generate_highlevel_diagram(self, flow_data: Dict) -> str:
        """Generate high-level flow diagram."""
        lines = ["```mermaid", "graph LR"]
        
        # Style definitions
        lines.append("    classDef sourceClass fill:#e1f5ff,stroke:#01579b,stroke-width:2px")
        lines.append("    classDef targetClass fill:#f3e5f5,stroke:#4a148c,stroke-width:2px")
        lines.append("    classDef intermediateClass fill:#fff9c4,stroke:#f57f17,stroke-width:2px")
        
        # Add nodes
        for node in flow_data['source_nodes']:
            safe_id = self._make_safe_id(node)
            lines.append(f"    {safe_id}[\"{node}\"]:::sourceClass")
        
        for node in flow_data['intermediate_nodes']:
            safe_id = self._make_safe_id(node)
            lines.append(f"    {safe_id}[\"{node}\"]:::intermediateClass")
        
        for node in flow_data['target_nodes']:
            safe_id = self._make_safe_id(node)
            lines.append(f"    {safe_id}[\"{node}\"]:::targetClass")
        
        # Add edges (simplified - one edge per source-target pair)
        edges_added = set()
        for alloc in flow_data['allocations']:
            source_id = self._make_safe_id(alloc['source'])
            target_id = self._make_safe_id(alloc['target'])
            edge_key = (source_id, target_id)
            
            if edge_key not in edges_added:
                lines.append(f"    {source_id} --> {target_id}")
                edges_added.add(edge_key)
        
        lines.append("```")
        return "\n".join(lines)
    
    def _generate_detailed_diagram(self, flow_data: Dict) -> str:
        """Generate detailed flow diagram with allocation details."""
        lines = ["```mermaid", "graph TD"]
        
        # Style definitions
        lines.append("    classDef sourceClass fill:#e1f5ff,stroke:#01579b,stroke-width:2px")
        lines.append("    classDef targetClass fill:#f3e5f5,stroke:#4a148c,stroke-width:2px")
        lines.append("    classDef intermediateClass fill:#fff9c4,stroke:#f57f17,stroke-width:2px")
        
        # Add nodes with classes
        all_sources = set(a['source'] for a in flow_data['allocations'])
        all_targets = set(a['target'] for a in flow_data['allocations'])
        
        for node in all_sources:
            safe_id = self._make_safe_id(node)
            if node in flow_data['source_nodes']:
                lines.append(f"    {safe_id}[\"{node}\"]:::sourceClass")
            elif node in flow_data['intermediate_nodes']:
                lines.append(f"    {safe_id}[\"{node}\"]:::intermediateClass")
        
        for node in all_targets:
            if node not in all_sources:  # Avoid duplicates
                safe_id = self._make_safe_id(node)
                lines.append(f"    {safe_id}[\"{node}\"]:::targetClass")
        
        # Add edges with labels
        for i, alloc in enumerate(flow_data['allocations'][:50]):  # Limit to 50 for readability
            source_id = self._make_safe_id(alloc['source'])
            target_id = self._make_safe_id(alloc['target'])
            
            # Build edge label
            label_parts = []
            if 'driver' in alloc and not pd.isna(alloc['driver']):
                label_parts.append(str(alloc['driver'])[:20])
            if 'percentage' in alloc and not pd.isna(alloc['percentage']):
                label_parts.append(f"{alloc['percentage']}%")
            
            label = "<br>".join(label_parts) if label_parts else ""
            
            if label:
                lines.append(f"    {source_id} -->|{label}| {target_id}")
            else:
                lines.append(f"    {source_id} --> {target_id}")
        
        if len(flow_data['allocations']) > 50:
            lines.append(f"    note[\"... and {len(flow_data['allocations']) - 50} more allocations\"]")
        
        lines.append("```")
        return "\n".join(lines)
    
    def _make_safe_id(self, text: str) -> str:
        """Convert text to safe Mermaid node ID."""
        # Remove special characters and replace spaces with underscores
        safe = re.sub(r'[^a-zA-Z0-9_]', '_', str(text))
        # Ensure it starts with a letter
        if safe and not safe[0].isalpha():
            safe = 'N' + safe
        return safe or 'Node'
    
    def generate_markdown_report(self, flow_data: Dict, file_path: Path) -> str:
        """
        Generate comprehensive Markdown report.
        
        Args:
            flow_data: Flow analysis data
            file_path: Original input file path
            
        Returns:
            Markdown report as string
        """
        logger.info("Generating Markdown report...")
        
        lines = []
        
        # Title
        lines.append("# Apptio Cost Allocation Flow Analysis")
        lines.append("")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Source File:** `{file_path.name}`")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        # Overview
        lines.append("## 📊 Overview")
        lines.append("")
        lines.append("This document explains how costs flow through your Apptio allocation model.")
        lines.append("The analysis identifies source cost pools, intermediate transformation steps,")
        lines.append("and final target cost objects, making it easy to understand the allocation logic.")
        lines.append("")
        
        # Key Metrics
        lines.append("### Key Metrics")
        lines.append("")
        lines.append(f"- **Total Cost Objects:** {flow_data['total_nodes']}")
        lines.append(f"- **Source Pools:** {len(flow_data['source_nodes'])}")
        lines.append(f"- **Intermediate Objects:** {len(flow_data['intermediate_nodes'])}")
        lines.append(f"- **Final Targets:** {len(flow_data['target_nodes'])}")
        lines.append(f"- **Total Allocations:** {flow_data['total_allocations']}")
        lines.append(f"- **Allocation Stages:** {len(flow_data['stages'])}")
        lines.append("")
        
        # Inputs Detected
        lines.append("## 📥 Input Sources")
        lines.append("")
        lines.append("These are the **starting points** of your cost allocation model.")
        lines.append("Costs originate from these pools and flow downstream to other objects.")
        lines.append("")
        
        if flow_data['source_nodes']:
            for i, source in enumerate(flow_data['source_nodes'], 1):
                # Count how many targets this source allocates to
                target_count = len([a for a in flow_data['allocations'] if a['source'] == source])
                lines.append(f"{i}. **{source}** → allocates to {target_count} target(s)")
        else:
            lines.append("*No pure source nodes detected. All nodes receive allocations from others.*")
        
        lines.append("")
        
        # Allocation Flow Summary
        lines.append("## 🔄 Allocation Flow Summary")
        lines.append("")
        lines.append("The allocation model processes costs in multiple stages:")
        lines.append("")
        
        if flow_data['stages']:
            for stage in flow_data['stages']:
                lines.append(f"### Stage {stage['stage']}")
                lines.append("")
                lines.append(f"**From:** {', '.join(stage['sources'][:5])}")
                if len(stage['sources']) > 5:
                    lines.append(f"*(and {len(stage['sources']) - 5} more)*")
                lines.append("")
                lines.append(f"**To:** {', '.join(stage['targets'][:5])}")
                if len(stage['targets']) > 5:
                    lines.append(f"*(and {len(stage['targets']) - 5} more)*")
                lines.append("")
                lines.append(f"**Allocations in this stage:** {stage['allocation_count']}")
                lines.append("")
        else:
            lines.append("*Single-stage allocation model detected.*")
            lines.append("")
        
        # Step-by-Step Explanation
        lines.append("## 📝 Step-by-Step Allocation Logic")
        lines.append("")
        lines.append("Here's how costs move through the model in plain English:")
        lines.append("")
        
        # Group allocations by source for better readability
        by_source = {}
        for alloc in flow_data['allocations']:
            source = alloc['source']
            if source not in by_source:
                by_source[source] = []
            by_source[source].append(alloc)
        
        step_num = 1
        for source in sorted(by_source.keys())[:20]:  # Limit to 20 sources for readability
            allocs = by_source[source]
            lines.append(f"### Step {step_num}: {source}")
            lines.append("")
            
            if len(allocs) == 1:
                alloc = allocs[0]
                lines.append(f"Costs from **{source}** are allocated to **{alloc['target']}**")
                
                if 'driver' in alloc and not pd.isna(alloc['driver']):
                    lines.append(f"using the **{alloc['driver']}** driver")
                
                if 'percentage' in alloc and not pd.isna(alloc['percentage']):
                    lines.append(f"at **{alloc['percentage']}%**")
                elif 'weight' in alloc and not pd.isna(alloc['weight']):
                    lines.append(f"with weight **{alloc['weight']}**")
                
                lines.append(".")
            else:
                lines.append(f"Costs from **{source}** are split across {len(allocs)} targets:")
                lines.append("")
                for alloc in allocs:
                    target = alloc['target']
                    details = []
                    
                    if 'percentage' in alloc and not pd.isna(alloc['percentage']):
                        details.append(f"{alloc['percentage']}%")
                    if 'driver' in alloc and not pd.isna(alloc['driver']):
                        details.append(f"via {alloc['driver']}")
                    
                    detail_str = f" ({', '.join(details)})" if details else ""
                    lines.append(f"- **{target}**{detail_str}")
            
            lines.append("")
            step_num += 1
        
        if len(by_source) > 20:
            lines.append(f"*... and {len(by_source) - 20} more allocation sources*")
            lines.append("")
        
        # High-Level Flow Diagram
        lines.append("## 🗺️ High-Level Flow Diagram")
        lines.append("")
        lines.append("This diagram shows the overall flow of costs through your model:")
        lines.append("")
        lines.append(self._generate_highlevel_diagram(flow_data))
        lines.append("")
        
        # Detailed Flow Diagram
        lines.append("## 🔍 Detailed Flow Diagram")
        lines.append("")
        lines.append("This diagram includes allocation drivers and percentages:")
        lines.append("")
        lines.append(self._generate_detailed_diagram(flow_data))
        lines.append("")
        
        # Allocation Patterns
        lines.append("## 🎯 Allocation Patterns")
        lines.append("")
        patterns = flow_data['patterns']
        
        if patterns['one_to_many']:
            lines.append(f"### One-to-Many Allocations ({len(patterns['one_to_many'])})")
            lines.append("")
            lines.append("These cost pools split their costs across multiple targets:")
            lines.append("")
            for pattern in patterns['one_to_many'][:10]:
                lines.append(f"- **{pattern['source']}** → {pattern['target_count']} targets")
            if len(patterns['one_to_many']) > 10:
                lines.append(f"- *... and {len(patterns['one_to_many']) - 10} more*")
            lines.append("")
        
        if patterns['many_to_one']:
            lines.append(f"### Many-to-One Allocations ({len(patterns['many_to_one'])})")
            lines.append("")
            lines.append("These targets receive costs from multiple sources:")
            lines.append("")
            for pattern in patterns['many_to_one'][:10]:
                lines.append(f"- **{pattern['target']}** ← {pattern['source_count']} sources")
            if len(patterns['many_to_one']) > 10:
                lines.append(f"- *... and {len(patterns['many_to_one']) - 10} more*")
            lines.append("")
        
        if patterns['one_to_one']:
            lines.append(f"### Direct One-to-One Allocations ({len(patterns['one_to_one'])})")
            lines.append("")
            lines.append("These are simple direct allocations:")
            lines.append("")
            for pattern in patterns['one_to_one'][:5]:
                lines.append(f"- **{pattern['source']}** → **{pattern['target']}**")
            if len(patterns['one_to_one']) > 5:
                lines.append(f"- *... and {len(patterns['one_to_one']) - 5} more*")
            lines.append("")
        
        # Final Targets
        lines.append("## 🎯 Final Cost Targets")
        lines.append("")
        lines.append("These are the **end points** where costs ultimately land.")
        lines.append("These objects do not allocate costs to any other objects.")
        lines.append("")
        
        if flow_data['target_nodes']:
            for i, target in enumerate(flow_data['target_nodes'], 1):
                # Count how many sources allocate to this target
                source_count = len([a for a in flow_data['allocations'] if a['target'] == target])
                lines.append(f"{i}. **{target}** ← receives from {source_count} source(s)")
        else:
            lines.append("*No pure target nodes detected. All nodes allocate to others.*")
        
        lines.append("")
        
        # Key Observations
        lines.append("## 💡 Key Observations")
        lines.append("")
        
        observations = []
        
        # Complexity observation
        if len(flow_data['stages']) > 3:
            observations.append(f"- **Multi-stage model:** Your allocation model has {len(flow_data['stages'])} stages, indicating a complex cost flow with multiple transformation steps.")
        elif len(flow_data['stages']) == 1:
            observations.append("- **Simple model:** Your allocation model has a single stage, indicating direct allocations from sources to targets.")
        
        # Intermediate nodes
        if flow_data['intermediate_nodes']:
            observations.append(f"- **Intermediate transformations:** {len(flow_data['intermediate_nodes'])} objects act as both receivers and allocators, serving as transformation or aggregation points.")
        
        # Pattern observations
        if len(patterns['one_to_many']) > len(patterns['many_to_one']):
            observations.append("- **Distribution model:** More one-to-many allocations suggest a model focused on distributing costs from shared pools.")
        elif len(patterns['many_to_one']) > len(patterns['one_to_many']):
            observations.append("- **Aggregation model:** More many-to-one allocations suggest a model focused on aggregating costs into consolidated targets.")
        
        # Circular references
        if patterns['circular']:
            observations.append(f"- **⚠️ Circular references detected:** {len(patterns['circular'])} potential circular allocation paths found. Review these carefully.")
        
        if observations:
            lines.extend(observations)
        else:
            lines.append("- Standard allocation model structure detected.")
        
        lines.append("")
        
        # Data Quality Warnings
        if self.warnings:
            lines.append("## ⚠️ Data Quality Warnings")
            lines.append("")
            lines.append("The following issues were detected in the input data:")
            lines.append("")
            for warning in self.warnings[:20]:
                lines.append(f"- {warning}")
            if len(self.warnings) > 20:
                lines.append(f"- *... and {len(self.warnings) - 20} more warnings*")
            lines.append("")
            lines.append("**Recommendation:** Review and clean the source data to ensure accurate analysis.")
            lines.append("")
        
        # Footer
        lines.append("---")
        lines.append("")
        lines.append("## 📚 Understanding This Report")
        lines.append("")
        lines.append("**Source Nodes:** Cost pools that originate costs (no incoming allocations)")
        lines.append("")
        lines.append("**Intermediate Nodes:** Objects that receive costs and then allocate them further")
        lines.append("")
        lines.append("**Target Nodes:** Final destinations for costs (no outgoing allocations)")
        lines.append("")
        lines.append("**Allocation Driver:** The basis used to split costs (e.g., headcount, usage, square footage)")
        lines.append("")
        lines.append("**Allocation Percentage:** The proportion of costs allocated to each target")
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("*Report generated by Apptio Cost Allocation Analyzer v1.0.0*")
        
        return "\n".join(lines)
    
    def generate_html_report(self, markdown_content: str) -> str:
        """
        Generate HTML report with embedded Mermaid diagrams.
        
        Args:
            markdown_content: Markdown content to convert
            
        Returns:
            HTML content as string
        """
        # Simple HTML wrapper with Mermaid support
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Apptio Cost Allocation Flow Analysis</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #1976d2;
            border-bottom: 3px solid #1976d2;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #424242;
            margin-top: 30px;
            border-bottom: 2px solid #e0e0e0;
            padding-bottom: 8px;
        }}
        h3 {{
            color: #616161;
            margin-top: 20px;
        }}
        code {{
            background-color: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
        pre {{
            background-color: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        ul, ol {{
            margin-left: 20px;
        }}
        .mermaid {{
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .warning {{
            background-color: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px;
            margin: 15px 0;
        }}
        .info {{
            background-color: #e3f2fd;
            border-left: 4px solid #2196f3;
            padding: 15px;
            margin: 15px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div id="content"></div>
    </div>
    
    <script>
        mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
        
        // Simple markdown to HTML conversion
        const markdown = `{markdown_content.replace('`', '\\`')}`;
        
        let html = markdown
            .replace(/^# (.*$)/gim, '<h1>$1</h1>')
            .replace(/^## (.*$)/gim, '<h2>$2</h2>')
            .replace(/^### (.*$)/gim, '<h3>$1</h3>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/^- (.*$)/gim, '<li>$1</li>')
            .replace(/^---$/gim, '<hr>')
            .replace(/\n\n/g, '</p><p>')
            .replace(/^(.+)$/gim, '<p>$1</p>');
        
        // Wrap list items
        html = html.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
        
        document.getElementById('content').innerHTML = html;
    </script>
</body>
</html>"""
        return html
    
    def save_report(self, content: str, output_path: Path, format: str = 'md'):
        """
        Save report to file.
        
        Args:
            content: Report content
            output_path: Output file path
            format: Output format ('md' or 'html')
        """
        try:
            output_path.write_text(content, encoding='utf-8')
            print(f"✓ Report saved: {output_path}")
            logger.info(f"Report saved: {output_path}")
        except Exception as e:
            logger.error(f"Error saving report: {str(e)}")
            raise
    
    def run(self):
        """Main execution flow."""
        try:
            print("\n" + "="*70)
            print("  Starting Apptio Cost Allocation Analysis")
            print("="*70 + "\n")
            
            # Step 1: Get file path from user
            file_path = self.get_file_path_from_user()
            
            # Step 2: Read file
            print("\n📖 Reading file...")
            self.df = self.read_file(file_path)
            
            # Step 3: Clean data
            print("\n🧹 Cleaning data...")
            self.df = self.clean_data(self.df)
            
            # Step 4: Map columns
            print("\n🗺️  Mapping columns...")
            self.column_map = self.map_columns(self.df)
            
            # Step 5: Analyze flow
            print("\n🔍 Analyzing allocation flow...")
            self.flow_data = self.analyze_flow(self.df, self.column_map)
            
            # Step 6: Generate reports
            print("\n📝 Generating reports...")
            
            # Markdown report
            markdown_content = self.generate_markdown_report(self.flow_data, file_path)
            
            # Create output directory
            output_dir = Path('output')
            output_dir.mkdir(exist_ok=True)
            
            # Save Markdown
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            md_path = output_dir / f'allocation_analysis_{timestamp}.md'
            self.save_report(markdown_content, md_path, 'md')
            
            # Save HTML
            html_content = self.generate_html_report(markdown_content)
            html_path = output_dir / f'allocation_analysis_{timestamp}.html'
            self.save_report(html_content, html_path, 'html')
            
            # Summary
            print("\n" + "="*70)
            print("  ✅ ANALYSIS COMPLETE")
            print("="*70)
            print(f"\n📊 Analysis Summary:")
            print(f"   - Total nodes analyzed: {self.flow_data['total_nodes']}")
            print(f"   - Total allocations: {self.flow_data['total_allocations']}")
            print(f"   - Allocation stages: {len(self.flow_data['stages'])}")
            print(f"\n📁 Output files:")
            print(f"   - Markdown: {md_path}")
            print(f"   - HTML: {html_path}")
            
            if self.warnings:
                print(f"\n⚠️  {len(self.warnings)} data quality warnings detected")
                print(f"   See report for details")
            
            print("\n" + "="*70 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n❌ Analysis cancelled by user.")
            logger.info("Analysis cancelled by user")
            sys.exit(1)
        except Exception as e:
            print(f"\n\n❌ Error: {str(e)}")
            logger.error(f"Analysis failed: {str(e)}", exc_info=True)
            sys.exit(1)


def main():
    """Entry point for the script."""
    analyzer = ApptioAnalyzer()
    analyzer.run()


if __name__ == '__main__':
    main()

# Made with Bob
