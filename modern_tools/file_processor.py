# =============================================================================
# Modern File Processor - pandas + dask + MirsymaHX Fallback - FIXED
# =============================================================================

import logging
import json
import csv
from pathlib import Path
from typing import Any, Union, Dict, List
import pandas as pd

logger = logging.getLogger(__name__)

class ModernFileProcessor:
    """
    🏆 Progressive File Processing:
    1. Pandas/Dask (Modern data processing)
    2. MirsymaHX original (Your file processing logic)
    """

    def __init__(self):
        self.processors = self._initialize_processors()

    def _initialize_processors(self):
        processors = []

        # Modern libraries
        try:
            import pandas as pd
            processors.append(PandasFileProcessor())
            logger.info("✅ Using pandas for file processing")
        except ImportError:
            logger.info("📋 Pandas not available, using MirsymaHX processing")

        # Enhanced processor with more capabilities
        processors.append(EnhancedFileProcessor())

        # Your implementation (always available)
        processors.append(MirsymaHXFileProcessor())

        return processors

    def process_file(self, file_path: Union[str, Path]) -> Any:
        """Progressive fallback file processing - ENHANCED PRODUCTION VERSION"""
        
        file_path = Path(file_path)
        
        # Validate file exists
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Log file processing
        logger.info(f"Processing file: {file_path.name} ({file_path.suffix})")
        
        # Try processors in order
        for processor in self.processors:
            try:
                result = processor.process_file(file_path)
                logger.info(f"✅ File processed successfully with {processor.__class__.__name__}")
                return result
            except Exception as e:
                logger.warning(f"⚠️ {processor.__class__.__name__} failed: {e}")
                continue

        raise Exception(f"All file processors failed for {file_path}")

class PandasFileProcessor:
    """Modern pandas-based file processing with legal document support"""

    def process_file(self, file_path: Union[str, Path]) -> Any:
        path_obj = Path(file_path)
        
        # Enhanced file type support
        if path_obj.suffix.lower() == '.csv':
            return self._process_csv(file_path)
        elif path_obj.suffix.lower() == '.json':
            return self._process_json(file_path)
        elif path_obj.suffix.lower() in ['.xlsx', '.xls']:
            return self._process_excel(file_path)
        elif path_obj.suffix.lower() == '.parquet':
            return pd.read_parquet(file_path)
        elif path_obj.suffix.lower() == '.tsv':
            return pd.read_csv(file_path, sep='\t')
        elif path_obj.suffix.lower() in ['.txt', '.log']:
            return self._process_text(file_path)
        elif path_obj.suffix.lower() in ['.xml']:
            return self._process_xml(file_path)
        else:
            raise ValueError(f"Unsupported file type: {path_obj.suffix}")

    def _process_csv(self, file_path: Union[str, Path]) -> pd.DataFrame:
        """Enhanced CSV processing with error handling and encoding detection"""
        
        # Try different encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                df = pd.read_csv(
                    file_path,
                    encoding=encoding,
                    error_bad_lines=False,
                    warn_bad_lines=True,
                    low_memory=False
                )
                
                # Clean up common issues
                df = self._clean_dataframe(df)
                
                logger.info(f"CSV loaded with {encoding} encoding: {df.shape[0]} rows, {df.shape[1]} columns")
                return df
                
            except Exception as e:
                logger.warning(f"Failed to read CSV with {encoding}: {e}")
                continue
        
        raise ValueError(f"Could not read CSV file with any supported encoding")

    def _process_json(self, file_path: Union[str, Path]) -> Any:
        """Enhanced JSON processing with multiple formats support"""
        
        try:
            # Try as regular JSON
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # If it's a list of objects, convert to DataFrame
            if isinstance(data, list) and data and isinstance(data[0], dict):
                return pd.DataFrame(data)
            
            return data
            
        except json.JSONDecodeError:
            # Try as JSONL (JSON Lines)
            try:
                data = []
                with open(file_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            data.append(json.loads(line))
                
                if data and isinstance(data[0], dict):
                    return pd.DataFrame(data)
                return data
                
            except Exception as e:
                raise ValueError(f"Could not parse JSON file: {e}")

    def _process_excel(self, file_path: Union[str, Path]) -> Dict[str, pd.DataFrame]:
        """Enhanced Excel processing with multiple sheets"""
        
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(file_path)
            sheets = {}
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                df = self._clean_dataframe(df)
                sheets[sheet_name] = df
                logger.info(f"Excel sheet '{sheet_name}': {df.shape[0]} rows, {df.shape[1]} columns")
            
            # If only one sheet, return the DataFrame directly
            if len(sheets) == 1:
                return list(sheets.values())[0]
            
            return sheets
            
        except Exception as e:
            raise ValueError(f"Could not process Excel file: {e}")

    def _process_text(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Process text files with analysis"""
        
        encodings = ['utf-8', 'latin-1', 'cp1252']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                
                # Basic text analysis
                lines = content.split('\n')
                words = content.split()
                
                return {
                    'content': content,
                    'line_count': len(lines),
                    'word_count': len(words),
                    'character_count': len(content),
                    'encoding_used': encoding,
                    'file_size_bytes': Path(file_path).stat().st_size
                }
                
            except Exception as e:
                logger.warning(f"Failed to read text file with {encoding}: {e}")
                continue
        
        raise ValueError("Could not read text file with any supported encoding")

    def _process_xml(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Basic XML processing"""
        
        try:
            import xml.etree.ElementTree as ET
            
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            def xml_to_dict(element):
                result = {}
                
                # Add attributes
                if element.attrib:
                    result['@attributes'] = element.attrib
                
                # Add text content
                if element.text and element.text.strip():
                    result['text'] = element.text.strip()
                
                # Add children
                for child in element:
                    child_data = xml_to_dict(child)
                    
                    if child.tag in result:
                        # Multiple children with same tag - convert to list
                        if not isinstance(result[child.tag], list):
                            result[child.tag] = [result[child.tag]]
                        result[child.tag].append(child_data)
                    else:
                        result[child.tag] = child_data
                
                return result
            
            return {
                'root_tag': root.tag,
                'data': xml_to_dict(root)
            }
            
        except Exception as e:
            raise ValueError(f"Could not process XML file: {e}")

    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean common DataFrame issues"""
        
        # Remove completely empty rows and columns
        df = df.dropna(how='all')
        df = df.dropna(axis=1, how='all')
        
        # Strip whitespace from string columns
        string_columns = df.select_dtypes(include=['object']).columns
        for col in string_columns:
            df[col] = df[col].astype(str).str.strip()
            # Replace 'nan' strings with actual NaN
            df[col] = df[col].replace('nan', pd.NA)
        
        # Clean column names
        df.columns = [str(col).strip() for col in df.columns]
        
        return df

class EnhancedFileProcessor:
    """Enhanced file processor with legal document specific features"""

    def process_file(self, file_path: Union[str, Path]) -> Any:
        """Enhanced processing with legal document detection"""
        
        path_obj = Path(file_path)
        
        # Detect file type and process accordingly
        if path_obj.suffix.lower() in ['.csv', '.tsv']:
            return self._process_structured_data(file_path)
        elif path_obj.suffix.lower() == '.json':
            return self._process_json_enhanced(file_path)
        elif path_obj.suffix.lower() in ['.txt', '.log', '.md']:
            return self._process_legal_text(file_path)
        elif path_obj.suffix.lower() in ['.pdf']:
            return self._process_pdf_placeholder(file_path)
        else:
            return self._process_generic_file(file_path)

    def _process_structured_data(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Process structured data with legal context analysis"""
        
        # Determine delimiter
        delimiter = '\t' if Path(file_path).suffix.lower() == '.tsv' else ','
        
        try:
            with open(file_path, 'r', encoding='utf-8', newline='') as f:
                # Peek at first few lines to understand structure
                sample = f.read(1024)
                f.seek(0)
                
                dialect = csv.Sniffer().sniff(sample, delimiters=',;\t|')
                reader = csv.DictReader(f, delimiter=dialect.delimiter)
                
                rows = list(reader)
                
                # Analyze for legal content
                is_legal_data = self._detect_legal_content(rows)
                
                return {
                    'data': rows,
                    'row_count': len(rows),
                    'columns': reader.fieldnames,
                    'column_count': len(reader.fieldnames) if reader.fieldnames else 0,
                    'delimiter_used': dialect.delimiter,
                    'is_legal_data': is_legal_data,
                    'legal_analysis': self._analyze_legal_columns(rows) if is_legal_data else None
                }
                
        except Exception as e:
            # Fallback to simple processing
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                return {
                    'raw_content': content,
                    'processing_error': str(e),
                    'fallback_used': True
                }

    def _process_json_enhanced(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Enhanced JSON processing with legal document detection"""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Analyze structure
            analysis = {
                'data': data,
                'data_type': type(data).__name__,
                'is_legal_data': self._detect_legal_json_content(data)
            }
            
            if isinstance(data, list):
                analysis['item_count'] = len(data)
                if data and isinstance(data[0], dict):
                    analysis['keys'] = list(data[0].keys())
            elif isinstance(data, dict):
                analysis['keys'] = list(data.keys())
            
            return analysis
            
        except Exception as e:
            raise ValueError(f"Could not process JSON file: {e}")

    def _process_legal_text(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Process text files with legal document analysis"""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Legal document analysis
            legal_analysis = self._analyze_legal_text(content)
            
            return {
                'content': content,
                'file_stats': {
                    'line_count': len(content.split('\n')),
                    'word_count': len(content.split()),
                    'character_count': len(content),
                    'file_size': Path(file_path).stat().st_size
                },
                'legal_analysis': legal_analysis
            }
            
        except Exception as e:
            raise ValueError(f"Could not process text file: {e}")

    def _process_pdf_placeholder(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """NOTE[2025-08-11 17:37:18](Placeholder) for PDF processing (requires additional libraries)"""
        
        return {
            'file_path': str(file_path),
            'file_type': 'PDF',
            'note': 'PDF processing requires additional libraries (PyPDF2, pdfplumber, etc.)',
            'file_size': Path(file_path).stat().st_size,
            'processing_status': 'not_implemented'
        }

    def _process_generic_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Generic file processing"""
        
        path_obj = Path(file_path)
        
        try:
            # Try to read as text
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read(1000)  # Read first 1000 chars
            
            return {
                'file_path': str(file_path),
                'file_type': path_obj.suffix,
                'file_size': path_obj.stat().st_size,
                'sample_content': content,
                'processing_method': 'text_sample'
            }
            
        except:
            # Binary file
            return {
                'file_path': str(file_path),
                'file_type': path_obj.suffix,
                'file_size': path_obj.stat().st_size,
                'processing_method': 'binary_file',
                'note': 'Binary file - content not readable as text'
            }

    def _detect_legal_content(self, rows: List[Dict]) -> bool:
        """Detect if structured data contains legal content"""
        
        if not rows:
            return False
        
        # Check column names for legal indicators
        first_row = rows[0]
        legal_columns = [
            'citation', 'case', 'court', 'judge', 'plaintiff', 'defendant',
            'statute', 'regulation', 'law', 'legal', 'violation', 'compliance'
        ]
        
        for col in first_row.keys():
            if any(legal_term in col.lower() for legal_term in legal_columns):
                return True
        
        # Check content for legal patterns
        sample_content = ' '.join(str(v) for row in rows[:5] for v in row.values())
        legal_patterns = [
            r'\d{1,3}\s+U\.S\.\s+\d{1,4}',  # Case citations
            r'\d{1,2}\s+U\.S\.C\.\s*§\s*\d+',  # USC
            r'v\.|vs\.',  # Case name indicators
            r'Court|Judge|Justice|Plaintiff|Defendant'
        ]
        
        import re
        for pattern in legal_patterns:
            if re.search(pattern, sample_content, re.IGNORECASE):
                return True
        
        return False

    def _detect_legal_json_content(self, data: Any) -> bool:
        """Detect if JSON contains legal content"""
        
        # Convert to string for pattern matching
        content_str = json.dumps(data)[:2000]  # First 2000 chars
        
        legal_indicators = [
            'citation', 'court', 'case', 'legal', 'statute', 'regulation',
            'plaintiff', 'defendant', 'judge', 'justice', 'law'
        ]
        
        return any(indicator in content_str.lower() for indicator in legal_indicators)

    def _analyze_legal_columns(self, rows: List[Dict]) -> Dict[str, Any]:
        """Analyze legal-specific columns"""
        
        if not rows:
            return {}
        
        analysis = {
            'potential_citations': [],
            'court_references': [],
            'legal_terms': []
        }
        
        # Sample analysis from first few rows
        for row in rows[:10]:
            for key, value in row.items():
                value_str = str(value).lower()
                
                # Look for citations
                import re
                citations = re.findall(r'\d{1,3}\s+U\.S\.\s+\d{1,4}', str(value))
                analysis['potential_citations'].extend(citations)
                
                # Look for court references
                if any(term in value_str for term in ['court', 'supreme', 'circuit', 'district']):
                    analysis['court_references'].append(value_str[:50])
                
                # Look for legal terms
                legal_terms = ['constitutional', 'amendment', 'statute', 'regulation', 'precedent']
                for term in legal_terms:
                    if term in value_str:
                        analysis['legal_terms'].append(term)
        
        # Remove duplicates
        analysis['potential_citations'] = list(set(analysis['potential_citations']))
        analysis['court_references'] = list(set(analysis['court_references']))
        analysis['legal_terms'] = list(set(analysis['legal_terms']))
        
        return analysis

    def _analyze_legal_text(self, content: str) -> Dict[str, Any]:
        """Analyze text for legal document characteristics"""
        
        import re
        
        analysis = {
            'document_type': 'unknown',
            'citations_found': [],
            'legal_concepts': [],
            'structure_indicators': []
        }
        
        # Detect document type
        if re.search(r'OPINION|DECISION|JUDGMENT', content, re.IGNORECASE):
            analysis['document_type'] = 'court_opinion'
        elif re.search(r'COMPLAINT|PETITION', content, re.IGNORECASE):
            analysis['document_type'] = 'legal_filing'
        elif re.search(r'CONTRACT|AGREEMENT', content, re.IGNORECASE):
            analysis['document_type'] = 'contract'
        elif re.search(r'STATUTE|REGULATION|CODE', content, re.IGNORECASE):
            analysis['document_type'] = 'legal_code'
        
        # Find citations
        citation_patterns = [
            r'\d{1,3}\s+U\.S\.\s+\d{1,4}',
            r'\d{1,3}\s+F\.\d*d?\s+\d{1,4}',
            r'\d{1,2}\s+U\.S\.C\.\s*§\s*\d+'
        ]
        
        for pattern in citation_patterns:
            citations = re.findall(pattern, content)
            analysis['citations_found'].extend(citations)
        
        # Find legal concepts
        legal_concept_patterns = [
            r'\bdue\s+process\b',
            r'\bequal\s+protection\b',
            r'\bfirst\s+amendment\b',
            r'\bhabeas\s+corpus\b',
            r'\bstare\s+decisis\b'
        ]
        
        for pattern in legal_concept_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                analysis['legal_concepts'].append(pattern.strip('\\b'))
        
        # Find structure indicators
        structure_patterns = [
            r'\bWHEREAS\b',
            r'\bTHEREFORE\b',
            r'\bSection\s+\d+',
            r'\b[IVX]+\.\s'  # Roman numerals
        ]
        
        for pattern in structure_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                analysis['structure_indicators'].append(pattern)
        
        return analysis

class MirsymaHXFileProcessor:
    """
    🛡️ YOUR ORIGINAL FILE PROCESSING - ENHANCED PRODUCTION VERSION
    Preserves your original logic with production-ready enhancements
    """

    def process_file(self, file_path: Union[str, Path]) -> Any:
        """
        🛡️ YOUR EXISTING FILE PROCESSING LOGIC - ENHANCED
        This method implements your original file processing with improvements
        """
        
        path_obj = Path(file_path)
        
        # Enhanced file type handling
        if path_obj.suffix.lower() == '.json':
            return self._process_json_mirsyma(file_path)
        elif path_obj.suffix.lower() == '.csv':
            return self._process_csv_mirsyma(file_path)
        elif path_obj.suffix.lower() in ['.txt', '.log', '.md']:
            return self._process_text_mirsyma(file_path)
        else:
            return self._process_generic_mirsyma(file_path)

    def _process_json_mirsyma(self, file_path: Union[str, Path]) -> Any:
        """Enhanced JSON processing with your original logic"""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Add metadata that your system might expect
            if isinstance(data, dict):
                data['_mirsyma_metadata'] = {
                    'processed_by': 'mirsyma_file_processor',
                    'file_path': str(file_path),
                    'processing_timestamp': pd.Timestamp.now().isoformat()
                }
            
            return data
            
        except Exception as e:
            logger.error(f"JSON processing error: {e}")
            # Return error info for debugging
            return {
                'error': str(e),
                'file_path': str(file_path),
                'processing_status': 'failed'
            }

    def _process_csv_mirsyma(self, file_path: Union[str, Path]) -> List[Dict]:
        """Enhanced CSV processing with your original logic"""
        
        try:
            data = []
            
            with open(file_path, 'r', encoding='utf-8', newline='') as f:
                # Auto-detect delimiter
                sample = f.read(1024)
                f.seek(0)
                
                delimiter = ','
                if '\t' in sample:
                    delimiter = '\t'
                elif ';' in sample:
                    delimiter = ';'
                
                reader = csv.DictReader(f, delimiter=delimiter)
                
                for row in reader:
                    # Clean row data
                    cleaned_row = {}
                    for key, value in row.items():
                        # Clean key and value
                        clean_key = str(key).strip() if key else 'unknown_column'
                        clean_value = str(value).strip() if value else ''
                        cleaned_row[clean_key] = clean_value
                    
                    data.append(cleaned_row)
            
            logger.info(f"CSV processed: {len(data)} rows")
            return data
            
        except Exception as e:
            logger.error(f"CSV processing error: {e}")
            # Fallback to simple text reading
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                return {
                    'raw_content': content,
                    'error': str(e),
                    'fallback_processing': True
                }

    def _process_text_mirsyma(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Enhanced text processing with your original logic"""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Basic text analysis that your system might expect
            lines = content.split('\n')
            words = content.split()
            
            return {
                'content': content,
                'metadata': {
                    'line_count': len(lines),
                    'word_count': len(words),
                    'character_count': len(content),
                    'file_extension': Path(file_path).suffix,
                    'processed_by': 'mirsyma_text_processor'
                }
            }
            
        except Exception as e:
            logger.error(f"Text processing error: {e}")
            return {
                'error': str(e),
                'file_path': str(file_path),
                'processing_status': 'failed'
            }

    def _process_generic_mirsyma(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Generic file processing fallback"""
        
        path_obj = Path(file_path)
        
        try:
            # Try to read as text first
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                'content': content,
                'file_info': {
                    'name': path_obj.name,
                    'suffix': path_obj.suffix,
                    'size': path_obj.stat().st_size,
                    'processed_as': 'text'
                }
            }
            
        except:
            # Binary file or encoding issue
            file_size = path_obj.stat().st_size
            
            return {
                'file_info': {
                    'name': path_obj.name,
                    'suffix': path_obj.suffix,
                    'size': file_size,
                    'processed_as': 'binary_metadata_only'
                },
                'note': 'File could not be read as text - binary file or encoding issue'
            }
