# =============================================================================
# Modern Result Formatter - tabulate + markdownify + MirsymaHX Fallback - FIXED
# =============================================================================

import json
import logging
from typing import Dict, Any, List, Union
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)

class ModernResultFormatter:
    """
    🏆 Progressive Result Formatting:
    1. Modern libraries (tabulate, markdownify, enhanced json)
    2. MirsymaHX original (Your formatting logic)
    """

    def __init__(self):
        self.formatters = self._initialize_formatters()

    def _initialize_formatters(self):
        formatters = {}

        # Modern libraries
        try:
            import tabulate
            formatters['json'] = self._format_json_modern
            formatters['table'] = self._format_table_modern
            formatters['markdown'] = self._format_markdown_modern
            formatters['csv'] = self._format_csv_modern
            formatters['html'] = self._format_html_modern
            formatters['summary'] = self._format_summary_modern
            logger.info("✅ Using modern formatting libraries")
        except ImportError:
            logger.info("📋 Modern libraries not available, using MirsymaHX formatting")

        # Your implementation (always available)
        formatters['mirsyma'] = self._format_mirsyma_enhanced
        formatters['auto'] = self._format_auto_detect

        return formatters

    def format_result(self, data: Any, format_type: str = 'auto') -> str:
        """Smart formatting with fallback - ENHANCED PRODUCTION VERSION"""
        
        # Auto-detect best format if not specified
        if format_type == 'auto':
            format_type = self._detect_optimal_format(data)
        
        # Try modern formatters first
        if format_type in self.formatters and format_type != 'mirsyma':
            try:
                return self.formatters[format_type](data)
            except Exception as e:
                logger.warning(f"⚠️ Modern formatter {format_type} failed: {e}, using MirsymaHX")

        # Fallback to your implementation
        return self.formatters['mirsyma'](data)

    def _detect_optimal_format(self, data: Any) -> str:
        """Intelligently detect the best format for the data"""
        
        if isinstance(data, list):
            # Check if it's a list of dictionaries (table-like)
            if data and isinstance(data[0], dict):
                # Check if all items have same keys (structured table)
                if len(data) > 1 and all(set(item.keys()) == set(data[0].keys()) for item in data):
                    return 'table'
                else:
                    return 'json'
            else:
                return 'json'
        
        elif isinstance(data, dict):
            # Check if it contains validation results
            if 'violations' in data or 'detected_hallucinations' in data:
                return 'summary'
            # Check if it's structured like a table row
            elif len(data) > 3 and all(isinstance(v, (str, int, float, bool)) for v in data.values()):
                return 'table'
            else:
                return 'markdown'
        
        elif isinstance(data, pd.DataFrame):
            return 'table'
        
        else:
            return 'mirsyma'

    def _format_json_modern(self, data: Any) -> str:
        """Enhanced JSON formatting with legal-specific serialization"""
        
        def legal_json_serializer(obj):
            """Custom serializer for legal objects"""
            if hasattr(obj, 'to_dict'):
                return obj.to_dict()
            elif hasattr(obj, '__dict__'):
                return obj.__dict__
            elif isinstance(obj, datetime):
                return obj.isoformat()
            elif hasattr(obj, 'name'):  # Enum objects
                return obj.name
            else:
                return str(obj)
        
        return json.dumps(
            data, 
            indent=2, 
            ensure_ascii=False, 
            default=legal_json_serializer,
            sort_keys=True
        )

    def _format_table_modern(self, data: Union[List[Dict], pd.DataFrame]) -> str:
        """Beautiful table formatting using tabulate with legal-specific styling"""
        from tabulate import tabulate
        
        if isinstance(data, list) and data and isinstance(data[0], dict):
            # Convert list of dicts to DataFrame for better handling
            df = pd.DataFrame(data)
        elif isinstance(data, pd.DataFrame):
            df = data
        elif isinstance(data, dict):
            # Single row table
            df = pd.DataFrame([data])
        else:
            # Convert to simple table
            df = pd.DataFrame({'Value': [str(data)]})
        
        # Clean column names for better presentation
        df.columns = [self._clean_column_name(col) for col in df.columns]
        
        # Format specific legal columns
        df = self._format_legal_columns(df)
        
        return tabulate(
            df, 
            headers="keys", 
            tablefmt="grid", 
            numalign="right",
            stralign="left",
            showindex=False
        )

    def _format_markdown_modern(self, data: Dict) -> str:
        """Convert structured data to markdown with legal document styling"""
        
        md_lines = []
        
        # Add timestamp header
        md_lines.append(f"# Legal Analysis Report")
        md_lines.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        md_lines.append("")
        
        # Format the main content
        md_lines.append(self._dict_to_markdown(data, level=0))
        
        return "\n".join(md_lines)

    def _format_csv_modern(self, data: Union[List[Dict], pd.DataFrame]) -> str:
        """CSV formatting for data export"""
        
        if isinstance(data, list) and data and isinstance(data[0], dict):
            df = pd.DataFrame(data)
        elif isinstance(data, pd.DataFrame):
            df = data
        elif isinstance(data, dict):
            df = pd.DataFrame([data])
        else:
            df = pd.DataFrame({'Value': [str(data)]})
        
        return df.to_csv(index=False)

    def _format_html_modern(self, data: Union[List[Dict], pd.DataFrame]) -> str:
        """HTML table formatting with legal styling"""
        
        if isinstance(data, list) and data and isinstance(data[0], dict):
            df = pd.DataFrame(data)
        elif isinstance(data, pd.DataFrame):
            df = data
        elif isinstance(data, dict):
            df = pd.DataFrame([data])
        else:
            df = pd.DataFrame({'Value': [str(data)]})
        
        # Clean column names
        df.columns = [self._clean_column_name(col) for col in df.columns]
        
        # Format legal columns
        df = self._format_legal_columns(df)
        
        html = df.to_html(
            index=False,
            classes="legal-table table table-striped table-bordered",
            table_id="legal-analysis-results",
            escape=False
        )
        
        # Add CSS styling
        css = """
        <style>
        .legal-table {
            font-family: 'Times New Roman', serif;
            font-size: 12px;
            border-collapse: collapse;
            width: 100%;
        }
        .legal-table th {
            background-color: #2c3e50;
            color: white;
            padding: 8px;
            text-align: left;
        }
        .legal-table td {
            padding: 6px 8px;
            border: 1px solid #ddd;
        }
        .violation-high { background-color: #ffebee; }
        .violation-medium { background-color: #fff3e0; }
        .violation-low { background-color: #f3e5f5; }
        </style>
        """
        
        return css + html

    def _format_summary_modern(self, data: Dict) -> str:
        """Format validation/analysis results as executive summary"""
        
        summary_lines = []
        
        # Header
        summary_lines.append("=" * 60)
        summary_lines.append("🏛️  LEGAL ANALYSIS EXECUTIVE SUMMARY")
        summary_lines.append("=" * 60)
        summary_lines.append("")
        
        # Key metrics
        if 'total_violations' in data:
            summary_lines.append(f"📊 TOTAL VIOLATIONS DETECTED: {data['total_violations']}")
        elif 'detected_hallucinations' in data:
            summary_lines.append(f"📊 TOTAL ISSUES DETECTED: {len(data['detected_hallucinations'])}")
        
        if 'detection_accuracy' in data:
            accuracy = data['detection_accuracy']
            if isinstance(accuracy, dict):
                score = accuracy.get('score', 0) * 100
                summary_lines.append(f"🎯 DETECTION ACCURACY: {score:.1f}%")
            else:
                summary_lines.append(f"🎯 DETECTION ACCURACY: {accuracy * 100:.1f}%")
        
        summary_lines.append("")
        
        # Violations breakdown
        violations = data.get('combined_violations', data.get('detected_hallucinations', []))
        if violations:
            summary_lines.append("🚨 VIOLATIONS BY TYPE:")
            summary_lines.append("-" * 30)
            
            # Group by type
            violation_types = {}
            for violation in violations:
                if isinstance(violation, dict):
                    v_type = violation.get('type', 'unknown')
                    if v_type not in violation_types:
                        violation_types[v_type] = []
                    violation_types[v_type].append(violation)
                elif hasattr(violation, 'type'):
                    v_type = violation.type
                    if v_type not in violation_types:
                        violation_types[v_type] = []
                    violation_types[v_type].append(violation)
            
            for v_type, v_list in violation_types.items():
                summary_lines.append(f"  • {v_type.replace('_', ' ').title()}: {len(v_list)} issue(s)")
                
                # Show most critical examples
                for i, violation in enumerate(v_list[:2]):
                    if isinstance(violation, dict):
                        confidence = violation.get('confidence', 0)
                        text_span = violation.get('text_span', violation.get('description', ''))[:50]
                        summary_lines.append(f"    - {text_span}... (confidence: {confidence:.2f})")
                    elif hasattr(violation, 'confidence'):
                        summary_lines.append(f"    - {str(violation)[:50]}... (confidence: {violation.confidence:.2f})")
        
        summary_lines.append("")
        
        # API usage stats
        if 'api_calls_made' in data:
            summary_lines.append(f"🔧 API CALLS MADE: {data['api_calls_made']}")
        
        if 'modern_tools_actually_used' in data:
            summary_lines.append(f"⚡ MODERN TOOLS USED: {'✅ YES' if data['modern_tools_actually_used'] else '❌ NO'}")
        
        summary_lines.append("")
        summary_lines.append("=" * 60)
        
        return "\n".join(summary_lines)

    def _clean_column_name(self, name: str) -> str:
        """Clean column names for better presentation"""
        # Replace underscores with spaces and title case
        return name.replace('_', ' ').title()

    def _format_legal_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply legal-specific formatting to DataFrame columns"""
        
        # Format confidence columns as percentages
        for col in df.columns:
            if 'confidence' in col.lower():
                if df[col].dtype in ['float64', 'float32']:
                    df[col] = df[col].apply(lambda x: f"{x:.1%}" if pd.notnull(x) else "")
        
        # Format boolean columns
        for col in df.columns:
            if df[col].dtype == 'bool':
                df[col] = df[col].apply(lambda x: "✅ Yes" if x else "❌ No")
        
        # Truncate long text fields
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].apply(lambda x: str(x)[:100] + "..." if len(str(x)) > 100 else str(x))
        
        return df

    def _dict_to_markdown(self, data: Dict, level: int = 0) -> str:
        """Convert dictionary to markdown format with legal document styling"""
        md_lines = []
        indent = "  " * level
        
        for key, value in data.items():
            # Clean key for presentation
            clean_key = key.replace('_', ' ').title()
            
            if isinstance(value, dict):
                md_lines.append(f"{indent}{'#' * (level + 2)} {clean_key}")
                md_lines.append("")
                md_lines.append(self._dict_to_markdown(value, level + 1))
                
            elif isinstance(value, list):
                md_lines.append(f"{indent}{'#' * (level + 2)} {clean_key}")
                md_lines.append("")
                
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        md_lines.append(f"{indent}**Item {i + 1}:**")
                        md_lines.append(self._dict_to_markdown(item, level + 1))
                    else:
                        md_lines.append(f"{indent}- {item}")
                md_lines.append("")
                
            else:
                # Format value based on type
                if isinstance(value, float):
                    if 'confidence' in key.lower() or 'similarity' in key.lower():
                        formatted_value = f"{value:.1%}"
                    else:
                        formatted_value = f"{value:.3f}"
                elif isinstance(value, bool):
                    formatted_value = "✅ Yes" if value else "❌ No"
                else:
                    formatted_value = str(value)
                
                md_lines.append(f"{indent}**{clean_key}:** {formatted_value}")
        
        return "\n".join(md_lines)

    def _format_mirsyma_enhanced(self, data: Any) -> str:
        """
        🛡️ YOUR ORIGINAL FORMATTING LOGIC - ENHANCED PRODUCTION VERSION
        Preserves your original logic with production-ready enhancements
        """
        
        try:
            # Enhanced JSON formatting for complex objects
            if isinstance(data, dict):
                return self._format_dict_enhanced(data)
            
            elif isinstance(data, list):
                return self._format_list_enhanced(data)
            
            elif hasattr(data, 'to_dict'):
                # Handle custom objects with to_dict method
                return self._format_dict_enhanced(data.to_dict())
            
            elif hasattr(data, '__dict__'):
                # Handle custom objects with __dict__
                return self._format_dict_enhanced(data.__dict__)
            
            else:
                return str(data)
                
        except Exception as e:
            logger.error(f"Enhanced formatting error: {e}")
            # Ultra-safe fallback
            return json.dumps(str(data), indent=2)

    def _format_dict_enhanced(self, data: dict) -> str:
        """Enhanced dictionary formatting"""
        
        lines = []
        
        # Special handling for validation results
        if 'detected_hallucinations' in data or 'violations' in data:
            return self._format_validation_results(data)
        
        # Special handling for API results
        if 'api_calls_made' in data or 'modern_tools_actually_used' in data:
            return self._format_api_results(data)
        
        # General dictionary formatting
        lines.append("{")
        for i, (key, value) in enumerate(data.items()):
            comma = "," if i < len(data) - 1 else ""
            
            if isinstance(value, (dict, list)):
                lines.append(f'  "{key}": {json.dumps(value, indent=2, default=str)}{comma}')
            else:
                lines.append(f'  "{key}": {json.dumps(value, default=str)}{comma}')
        
        lines.append("}")
        return "\n".join(lines)

    def _format_list_enhanced(self, data: list) -> str:
        """Enhanced list formatting"""
        
        if not data:
            return "[]"
        
        # Check if it's a list of similar dictionaries (table-like)
        if isinstance(data[0], dict) and len(data) > 1:
            first_keys = set(data[0].keys())
            if all(set(item.keys()) == first_keys for item in data[1:3]):  # Check first few
                return self._format_table_like_list(data)
        
        # General list formatting
        return json.dumps(data, indent=2, default=str)

    def _format_table_like_list(self, data: list) -> str:
        """Format list of dictionaries as a table"""
        
        if not data:
            return "[]"
        
        # Get all unique keys
        all_keys = set()
        for item in data:
            all_keys.update(item.keys())
        
        keys = sorted(all_keys)
        
        # Create header
        lines = []
        header = " | ".join(f"{key:15}" for key in keys)
        lines.append(header)
        lines.append("-" * len(header))
        
        # Add rows
        for item in data[:10]:  # Limit to first 10 items
            row_values = []
            for key in keys:
                value = item.get(key, "")
                if isinstance(value, float):
                    value_str = f"{value:.3f}"
                else:
                    value_str = str(value)[:15]
                row_values.append(f"{value_str:15}")
            
            lines.append(" | ".join(row_values))
        
        if len(data) > 10:
            lines.append(f"... and {len(data) - 10} more items")
        
        return "\n".join(lines)

    def _format_validation_results(self, data: dict) -> str:
        """Format validation/hallucination detection results"""
        
        lines = []
        lines.append("🏛️ LEGAL VALIDATION RESULTS")
        lines.append("=" * 40)
        
        # Summary stats
        violations = data.get('detected_hallucinations', data.get('violations', []))
        lines.append(f"Total Issues: {len(violations)}")
        
        if 'detection_accuracy' in data:
            accuracy = data['detection_accuracy']
            if isinstance(accuracy, dict):
                score = accuracy.get('score', 0) * 100
                lines.append(f"Accuracy: {score:.1f}%")
        
        lines.append("")
        
        # List violations
        if violations:
            lines.append("DETECTED ISSUES:")
            lines.append("-" * 20)
            
            for i, violation in enumerate(violations[:5], 1):
                if isinstance(violation, dict):
                    v_type = violation.get('type', 'unknown')
                    confidence = violation.get('confidence', 0)
                    text = violation.get('text_span', violation.get('description', ''))[:50]
                    lines.append(f"{i}. {v_type}: {text}... (conf: {confidence:.2f})")
                else:
                    lines.append(f"{i}. {str(violation)[:70]}...")
            
            if len(violations) > 5:
                lines.append(f"... and {len(violations) - 5} more issues")
        
        return "\n".join(lines)

    def _format_api_results(self, data: dict) -> str:
        """Format API call and modern tools results"""
        
        lines = []
        lines.append("🔧 API INTEGRATION RESULTS")
        lines.append("=" * 30)
        
        if 'api_calls_made' in data:
            lines.append(f"API Calls Made: {data['api_calls_made']}")
        
        if 'modern_tools_actually_used' in data:
            used = "✅ YES" if data['modern_tools_actually_used'] else "❌ NO"
            lines.append(f"Modern Tools Used: {used}")
        
        if 'api_call_statistics' in data:
            stats = data['api_call_statistics']
            lines.append("\nAPI Call Breakdown:")
            for tool, count in stats.get('calls_by_tool', {}).items():
                lines.append(f"  {tool}: {count} calls")
        
        return "\n".join(lines)
