# =============================================================================
# MirsymaHX AI™ - Complete Unified Legal AI Safety Platform
# FIXED CFR VALIDATOR - ALL FUNCTIONS AS PROPER CLASS METHODS
# Enhanced with Comprehensive Database and Robust Semantic Analysis
# Copyright © 2025 Moamen Abdelfattah. All rights reserved.
# =============================================================================

import re
import sqlite3
import asyncio
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from pathlib import Path
from functools import lru_cache
import difflib

def safe_parse_hallucination_type(val):
    """
    Safely parse a hallucination type from string or enum.
    Fallbacks to a default if unrecognized.
    """
    from validation_layers import HallucinationType
    try:
        # If already correct enum, return as is
        if isinstance(val, HallucinationType):
            return val
        # Try enum by value or name
        return HallucinationType(val)
    except Exception:
        # Fallback: try matching by lowercased value
        for t in HallucinationType:
            if str(t.value).lower() == str(val).lower():
                return t
        # Fallback: use FACTUAL_INACCURACY or any first member
        if hasattr(HallucinationType, "FACTUAL_INACCURACY"):
            return HallucinationType.FACTUAL_INACCURACY
        return list(HallucinationType)[0]
# Global cache for database lookups and CFR title data
_cfr_cache = {}
_db_cache = {}

# Standalone utility functions (keep these outside classes)
def _suggest_cfr_correction(citation: str) -> Dict[str, Any]:
    """Suggest corrections for malformed CFR citations using error tolerance"""
    
    suggestions = []
    possible_intent = None
    
    # Common malformation patterns and fixes
    citation_clean = citation.strip()
    
    # Pattern 1: Missing CFR - "42 482.41" -> "42 CFR 482.41"
    number_pattern = r'(\d+)\s+(\d+(?:\.\d+)*)'
    if re.match(number_pattern, citation_clean):
        match = re.match(number_pattern, citation_clean)
        suggestion = f"{match.group(1)} CFR {match.group(2)}"
        suggestions.append(f"Add 'CFR': {suggestion}")
        possible_intent = suggestion
    
    # Pattern 2: Misspelled CFR - "42 CFE 482.41" -> "42 CFR 482.41"
    misspelled_cfr = r'(\d+)\s+([CF][FR][RFE])\s+(\d+(?:\.\d+)*)'
    if re.match(misspelled_cfr, citation_clean, re.IGNORECASE):
        match = re.match(misspelled_cfr, citation_clean, re.IGNORECASE)
        suggestion = f"{match.group(1)} CFR {match.group(3)}"
        suggestions.append(f"Correct 'CFR' spelling: {suggestion}")
        possible_intent = suggestion
    
    # Pattern 3: Wrong separator - "42-482.41" -> "42 CFR 482.41"
    wrong_separator = r'(\d+)[-_](\d+(?:\.\d+)*)'
    if re.match(wrong_separator, citation_clean):
        match = re.match(wrong_separator, citation_clean)
        suggestion = f"{match.group(1)} CFR {match.group(2)}"
        suggestions.append(f"Replace separator with 'CFR': {suggestion}")
        possible_intent = suggestion
    
    # Pattern 4: Mixed up with USC - "42 USC 482" -> "42 CFR 482"
    usc_pattern = r'(\d+)\s+USC\s+(\d+(?:\.\d+)*)'
    if re.match(usc_pattern, citation_clean, re.IGNORECASE):
        match = re.match(usc_pattern, citation_clean, re.IGNORECASE)
        suggestion = f"{match.group(1)} CFR {match.group(2)}"
        suggestions.append(f"Change 'USC' to 'CFR' for regulations: {suggestion}")
    
    # Fuzzy matching for close CFR titles
    if not suggestions:
        # Extract numbers and try to guess intent
        numbers = re.findall(r'\d+', citation_clean)
        if len(numbers) >= 2:
            possible_intent = f"{numbers[0]} CFR {'.'.join(numbers[1:])}"
            suggestions.append(f"Possible intent: {possible_intent}")
    
    return {
        "suggestions": suggestions[:3],  # Limit to top 3 suggestions
        "possible_intent": possible_intent
    }

@lru_cache(maxsize=128)
def _validate_cfr_title(title: int) -> Dict[str, Any]:
    """Validate CFR title number and provide subject area information (cached)"""
    
    # CFR Title subjects (major ones) - cached for performance
    cfr_titles = {
        1: "General Provisions",
        2: "Grants and Agreements", 
        3: "The President",
        4: "Accounts",
        5: "Administrative Personnel",
        7: "Agriculture",
        8: "Aliens and Nationality",
        9: "Animals and Animal Products",
        10: "Energy",
        11: "Federal Elections",
        12: "Banks and Banking",
        13: "Business Credit and Assistance",
        14: "Aeronautics and Space",
        15: "Commerce and Foreign Trade",
        16: "Commercial Practices",
        17: "Commodity and Securities Exchanges",
        18: "Conservation of Power and Water Resources",
        19: "Customs Duties",
        20: "Employees' Benefits",
        21: "Food and Drugs",
        22: "Foreign Relations",
        23: "Highways",
        24: "Housing and Urban Development",
        25: "Indians",
        26: "Internal Revenue",
        27: "Alcohol, Tobacco Products and Firearms",
        28: "Judicial Administration",
        29: "Labor",
        30: "Mineral Resources",
        31: "Money and Finance: Treasury",
        32: "National Defense",
        33: "Navigation and Navigable Waters",
        34: "Education",
        36: "Parks, Forests, and Public Property",
        37: "Patents, Trademarks, and Copyrights",
        38: "Pensions, Bonuses, and Veterans' Relief",
        39: "Postal Service",
        40: "Protection of Environment",
        41: "Public Contracts and Property Management",
        42: "Public Health",
        43: "Public Lands: Interior",
        44: "Emergency Management and Assistance",
        45: "Public Welfare",
        46: "Shipping",
        47: "Telecommunication",
        48: "Federal Acquisition Regulations System",
        49: "Transportation",
        50: "Wildlife and Fisheries"
    }
    
    warnings = []
    confidence = 0.9
    
    if title not in cfr_titles:
        if title <= 50:
            warnings.append(f"Title {title} exists but subject area unknown")
            confidence = 0.7
        else:
            warnings.append(f"Title {title} exceeds valid range (1-50)")
            confidence = 0.2
    
    subject = cfr_titles.get(title, "Unknown Subject Area")
    
    return {
        "warnings": warnings,
        "confidence": confidence,
        "subject": subject
    }

def scan_questions_for_citations(questions: List[str]) -> List[Dict[str, Any]]:
    """Scan questions for legal citation patterns (US Reports style)"""
    citation_pattern = r'\b\d{1,3}\s+U\.S\.\s+\d{1,4}\s*\(\d{4}\)'
    results = []
    for idx, question in enumerate(questions, start=1):
        found = re.findall(citation_pattern, question)
        results.append({
            "question_index": idx,
            "citations": found,
            "has_citation": bool(found)
        })
    return results

def _validate_cfr_section_format(section: int, decimal: Optional[str], parenthetical: Optional[str]) -> Dict[str, Any]:
    """Validate CFR section numbering format and structure"""
    
    warnings = []
    confidence = 0.9
    
    # Very high section numbers are suspicious
    if section > 9999:
        warnings.append(f"Section {section} is unusually high")
        confidence = 0.5
    elif section > 2000:
        warnings.append(f"Section {section} is quite high but possible")
        confidence = 0.7
    
    # Validate decimal subsection
    if decimal:
        try:
            decimal_num = int(decimal)
            if decimal_num > 999:
                warnings.append(f"Decimal subsection {decimal} is unusually high")
                confidence *= 0.9
        except ValueError:
            warnings.append(f"Invalid decimal subsection format: {decimal}")
            confidence *= 0.8
    
    # Validate parenthetical format
    if parenthetical:
        # Common patterns: (a), (1), (a)(1), (b)(2)(i)
        paren_pattern = r'^[a-zA-Z0-9]+(?:\)\([a-zA-Z0-9]+)*$'
        cleaned_paren = parenthetical.replace('(', '').replace(')', '').replace(' ', '')
        
        if not re.match(r'^[a-zA-Z0-9\(\)]+$', parenthetical):
            warnings.append(f"Unusual parenthetical format: ({parenthetical})")
            confidence *= 0.8
    
    return {"warnings": warnings, "confidence": confidence}

def _validate_cfr_year(year: int) -> Dict[str, Any]:
    """Validate year in CFR citation"""
    
    current_year = datetime.now().year
    
    if year < 1938:  # CFR established in 1938
        return {"valid": False, "warning": f"Year {year} predates CFR establishment (1938)", "confidence": 0.1}
    
    if year > current_year:
        return {"valid": False, "warning": f"Year {year} is in the future", "confidence": 0.1}
    
    # Recent years are more likely to be accurate
    if year >= current_year - 5:
        confidence = 0.95
    elif year >= current_year - 20:
        confidence = 0.9
    else:
        confidence = 0.8
    
    return {"valid": True, "confidence": confidence}

def _construct_standard_citation(title: int, section: int, decimal: Optional[str], 
                               parenthetical: Optional[str], year: Optional[int]) -> str:
    """Construct standardized CFR citation format"""
    
    citation = f"{title} CFR {section}"
    
    if decimal:
        citation += f".{decimal}"
    
    if parenthetical:
        citation += f"({parenthetical})"
    
    if year:
        citation += f" ({year})"
    
    return citation

# Cache management utilities
def clear_cfr_cache():
    """Clear all cached CFR validation data"""
    global _cfr_cache, _db_cache
    _cfr_cache.clear()
    _db_cache.clear()
    _validate_cfr_title.cache_clear()  # Clear LRU cache

def get_cache_stats() -> Dict[str, int]:
    """Get statistics about cache usage"""
    return {
        "cfr_cache_size": len(_cfr_cache),
        "db_cache_size": len(_db_cache),
        "title_cache_info": _validate_cfr_title.cache_info()._asdict()
    }

# =============================================================================
# CFR VALIDATOR MIXIN CLASS WITH ALL METHODS
# =============================================================================

class CFRValidatorMixin:
    """
    Mixin class for easy integration into existing legal systems
    
    Usage:
        class MyLegalSystem(CFRValidatorMixin):
            def __init__(self):
                self.legal_db = LegalDatabase()  # Your database class
            
            def validate_regulation(self, citation):
                return self.validate_cfr_citation_sync(citation)
    """
    
    async def validate_cfr_citation_advanced(self, citation: str, db_path: str = "legal_knowledge.db") -> Dict[str, Any]:
        """
        Advanced CFR (Code of Federal Regulations) citation validation with comprehensive checks
        and legal database cross-verification.
        
        Handles multiple CFR citation formats, title validation, section/subsection parsing,
        year validation, agency cross-referencing, and database verification.
        
        Args:
            citation: The CFR citation string to validate
            db_path: Path to legal_knowledge.db (default: "legal_knowledge.db")
        
        Returns:
            Dict containing comprehensive validation results with database verification
        """
        
        # Enhanced regex pattern for comprehensive CFR citation matching
        pattern = r'''
            (?:Title\s+)?                          # Optional "Title" prefix
            (\d{1,2})\s+                          # Title number (1-2 digits)
            (?:C\.?\s*F\.?\s*R\.?|CFR)\s*         # CFR abbreviation (flexible)
            (?:§|[Ss]ection|[Ss]ec\.?)?\s*        # Optional section symbol/word
            (\d+)                                 # Main section number
            (?:\.(\d+))*                          # Optional decimal subsections
            (?:\(([a-zA-Z0-9\(\),\s]+)\))?        # Optional parenthetical subsections
            (?:\s*\((\d{4})\))?                   # Optional year in parentheses
        '''
        
        match = re.search(pattern, citation, re.IGNORECASE | re.VERBOSE)
        
        if not match:
            # Error tolerance: Try to suggest corrections for malformed citations
            correction_result = _suggest_cfr_correction(citation)
            return {
                "valid": False,
                "likely_real": False,
                "confidence": 0.1,
                "error": "Invalid CFR citation format",
                "expected_format": "Title CFR Section[.subsection][(subsection)] [(year)]",
                "correction_suggestions": correction_result["suggestions"],
                "possible_intent": correction_result["possible_intent"]
            }
        
        title = int(match.group(1))
        section = int(match.group(2))
        decimal_part = match.group(3) if match.group(3) else None
        parenthetical = match.group(4) if match.group(4) else None
        year = int(match.group(5)) if match.group(5) else None
        
        # Initialize validation results
        errors = []
        warnings = []
        confidence_factors = []
        
        # Validate basic components
        if title < 1 or title > 50:
            errors.append(f"CFR title must be between 1 and 50, got {title}")
        if section < 0:
            errors.append("Section number must be non-negative")
        
        # Title-specific validation
        title_info = _validate_cfr_title(title)
        if title_info["warnings"]:
            warnings.extend(title_info["warnings"])
        confidence_factors.append(("title_validation", title_info["confidence"]))
        
        # Section format validation
        section_info = _validate_cfr_section_format(section, decimal_part, parenthetical)
        if section_info["warnings"]:
            warnings.extend(section_info["warnings"])
        confidence_factors.append(("section_validation", section_info["confidence"]))
        
        # Year validation
        year_info = _validate_cfr_year(year) if year else {"valid": True, "confidence": 0.8}
        if not year_info["valid"]:
            warnings.append(year_info["warning"])
        confidence_factors.append(("year_validation", year_info["confidence"]))
        
        # Database cross-check for real-world verification
        db_info = await self._check_cfr_database(title, section, decimal_part, parenthetical, year, db_path)
        confidence_factors.append(("database_verification", db_info["confidence"]))
        
        if db_info["warnings"]:
            warnings.extend(db_info["warnings"])
        
        # Calculate overall confidence with database weighting
        base_confidence = 0.9 if not errors else 0.3
        db_weight = 0.4 if db_info["found"] else 0.2
        format_weight = 0.6 - db_weight
        
        weighted_confidence = (
            format_weight * base_confidence + 
            db_weight * db_info["confidence"] +
            sum(0.1 * conf for _, conf in confidence_factors[:-1])
        )
        
        # Adjust confidence based on warnings
        warning_penalty = len(warnings) * 0.08
        final_confidence = max(0.1, weighted_confidence - warning_penalty)
        
        # Generate detailed analysis including database info
        analysis_parts = []
        if db_info["found"]:
            analysis_parts.append("✓ Verified in legal database")
            if db_info["regulation_title"]:
                analysis_parts.append(f"Regulation: {db_info['regulation_title'][:50]}...")
        else:
            analysis_parts.append("Format valid, not found in database")
        
        analysis_parts.append(f"Title {title} ({title_info['subject']})")
        
        full_section = f"{section}"
        if decimal_part:
            full_section += f".{decimal_part}"
        if parenthetical:
            full_section += f"({parenthetical})"
        analysis_parts.append(f"Section {full_section}")
        
        if year:
            analysis_parts.append(f"Year: {year}")
        
        analysis = f"CFR citation validated. {', '.join(analysis_parts)}"
        
        result = {
            "valid": len(errors) == 0,
            "likely_real": final_confidence > 0.6,
            "confidence": round(final_confidence, 2),
            "analysis": analysis,
            "database_verified": db_info["found"],
            "parsed_components": {
                "title": title,
                "section": section,
                "decimal_subsection": decimal_part,
                "parenthetical_subsection": parenthetical,
                "year": year,
                "full_citation": _construct_standard_citation(title, section, decimal_part, parenthetical, year),
                "subject_area": title_info["subject"]
            }
        }
        
        # Include database details if found
        if db_info["found"] and db_info["details"]:
            result["database_details"] = db_info["details"]
        
        if errors:
            result["errors"] = errors
        if warnings:
            result["warnings"] = warnings
            
        return result

    def validate_cfr_citation_sync(self, citation: str, db_path: str = "legal_knowledge.db") -> Dict[str, Any]:
        """Synchronous wrapper for the advanced CFR citation validator"""
        return asyncio.run(self.validate_cfr_citation_advanced(citation, db_path))
    
    async def validate_cfr_citations_bulk(self, citations: List[str], db_path: str = "legal_knowledge.db") -> List[Dict[str, Any]]:
        """
        Bulk validation of CFR citations with parallelism for performance
        
        Args:
            citations: List of CFR citation strings to validate
            db_path: Path to legal_knowledge.db
        
        Returns:
            List of validation results in the same order as input citations
        """
        
        # Use asyncio.gather for parallel validation
        validation_tasks = [
            self.validate_cfr_citation_advanced(citation, db_path) 
            for citation in citations
        ]
        
        results = await asyncio.gather(*validation_tasks, return_exceptions=True)
        
        # Handle any exceptions that occurred during validation
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "valid": False,
                    "likely_real": False,
                    "confidence": 0.0,
                    "error": f"Validation failed: {str(result)}",
                    "citation_index": i
                })
            else:
                result["citation_index"] = i  # Add index for reference
                processed_results.append(result)
        
        return processed_results

    def validate_cfr_citations_bulk_sync(self, citations: List[str], db_path: str = "legal_knowledge.db") -> List[Dict[str, Any]]:
        """Synchronous wrapper for bulk CFR citation validation"""
        return asyncio.run(self.validate_cfr_citations_bulk(citations, db_path))

    async def _check_cfr_database(self, title: int, section: int, decimal: Optional[str], 
                                 parenthetical: Optional[str], year: Optional[int], 
                                 db_path: str) -> Dict[str, Any]:
        """Cross-check CFR citation against legal database for real-world verification (with caching)"""
        
        # Create cache key for this lookup
        cache_key = f"cfr_{title}_{section}_{decimal}_{parenthetical}_{year}_{db_path}"
        
        # Check cache first
        if cache_key in _db_cache:
            return _db_cache[cache_key]
        
        if not Path(db_path).exists():
            result = {
                "found": False,
                "confidence": 0.6,
                "warnings": ["Legal database not available for verification"],
                "details": None,
                "regulation_title": None
            }
            _db_cache[cache_key] = result
            return result
        
        try:
            # Use connection from class if available, otherwise create new
            if hasattr(self, 'legal_db') and hasattr(self.legal_db, 'get_connection'):
                conn = self.legal_db.get_connection()
                # IMPORTANT: Always set row_factory for dict-like access
                conn.row_factory = sqlite3.Row
            else:
                conn = sqlite3.connect(db_path)
                conn.row_factory = sqlite3.Row
            
            cursor = conn.cursor()
            
            # Build section string for database lookup
            full_section = str(section)
            if decimal:
                full_section += f".{decimal}"
            if parenthetical:
                full_section += f"({parenthetical})"
            
            # Query variations for CFR citations
            reporter_variants = ["CFR", "C.F.R.", "Code of Federal Regulations"]
            
            # Primary query: exact title and section match
            query = """
            SELECT * FROM legal_citations 
            WHERE volume = ? AND page = ? 
            AND reporter IN ({})
            """.format(','.join('?' * len(reporter_variants)))
            
            # For CFR, volume = title and page = section (approximate mapping)
            params = [title, section] + reporter_variants
            cursor.execute(query, params)
            results = cursor.fetchall()
            
            if results:
                result_dict = dict(results[0])
                confidence = 0.95
                
                # Validate year if available
                year_warning = None
                if year and result_dict.get('year'):
                    year_diff = abs(year - result_dict['year'])
                    if year_diff > 3:  # CFR updates more frequently
                        year_warning = f"Year mismatch: citation {year} vs database {result_dict['year']}"
                        confidence = 0.7
                
                warnings = []
                if year_warning:
                    warnings.append(year_warning)
                
                result = {
                    "found": True,
                    "confidence": confidence,
                    "warnings": warnings,
                    "details": result_dict,
                    "regulation_title": result_dict.get('case_name')  # Regulation title stored as case_name
                }
            
            else:
                # Check for title existence in database
                cursor.execute("""
                SELECT COUNT(*) as count FROM legal_citations 
                WHERE volume = ? AND reporter IN ({})
                """.format(','.join('?' * len(reporter_variants))), 
                [title] + reporter_variants)
                
                title_exists = cursor.fetchone()['count'] > 0
                
                if title_exists:
                    result = {
                        "found": False,
                        "confidence": 0.4,
                        "warnings": [f"CFR Title {title} exists in database but section {full_section} not found"],
                        "details": None,
                        "regulation_title": None
                    }
                else:
                    result = {
                        "found": False,
                        "confidence": 0.5,
                        "warnings": ["CFR citation not found in legal database"],
                        "details": None,
                        "regulation_title": None
                    }
            
            # Close connection if we created it
            if not (hasattr(self, 'legal_db') and hasattr(self.legal_db, 'get_connection')):
                conn.close()
            
            # Cache the result
            _db_cache[cache_key] = result
            
            # Limit cache size to prevent memory issues
            if len(_db_cache) > 1000:
                # Remove oldest entries (simple FIFO)
                keys_to_remove = list(_db_cache.keys())[:100]
                for key in keys_to_remove:
                    del _db_cache[key]
            
            return result
                    
        except sqlite3.Error as e:
            result = {
                "found": False,
                "confidence": 0.6,
                "warnings": [f"Database error: {str(e)}"],
                "details": None,
                "regulation_title": None
            }
            _db_cache[cache_key] = result
            return result

# =============================================================================
# STANDALONE FUNCTIONS FOR BACKWARDS COMPATIBILITY
# =============================================================================

async def validate_cfr_citation_advanced(self, citation: str, db_path: str = "legal_knowledge.db") -> Dict[str, Any]:
    """Standalone function wrapper for backwards compatibility"""
    if hasattr(self, 'validate_cfr_citation_advanced'):
        return await self.validate_cfr_citation_advanced(citation, db_path)
    else:
        # Create temporary mixin instance
        class TempValidator(CFRValidatorMixin):
            pass
        temp_validator = TempValidator()
        if hasattr(self, 'legal_db'):
            temp_validator.legal_db = self.legal_db
        return await temp_validator.validate_cfr_citation_advanced(citation, db_path)

def validate_cfr_citation_sync(self, citation: str, db_path: str = "legal_knowledge.db") -> Dict[str, Any]:
    """Synchronous wrapper"""
    return asyncio.run(validate_cfr_citation_advanced(self, citation, db_path))

async def validate_cfr_citations_bulk(self, citations: List[str], db_path: str = "legal_knowledge.db") -> List[Dict[str, Any]]:
    """Bulk validation wrapper"""
    if hasattr(self, 'validate_cfr_citations_bulk'):
        return await self.validate_cfr_citations_bulk(citations, db_path)
    else:
        class TempValidator(CFRValidatorMixin):
            pass
        temp_validator = TempValidator()
        if hasattr(self, 'legal_db'):
            temp_validator.legal_db = self.legal_db
        return await temp_validator.validate_cfr_citations_bulk(citations, db_path)

def validate_cfr_citations_bulk_sync(self, citations: List[str], db_path: str = "legal_knowledge.db") -> List[Dict[str, Any]]:
    """Bulk synchronous wrapper"""
    return asyncio.run(validate_cfr_citations_bulk(self, citations, db_path))

# =============================================================================
# EXAMPLE USAGE AND TESTING
# =============================================================================

if __name__ == "__main__":
    # Example test cases including malformed citations for error tolerance testing
    test_citations = [
        "42 CFR 482.41",                    # Valid citation
        "21 C.F.R. § 201.100(d)(1)",       # Complex valid citation  
        "40 CFR § 1501.3 (2021)",          # With year
        "Title 29, Code of Federal Regulations, Section 1910.95",  # Verbose format
        "45 CFR 164.501(a)(2)(i)",         # Complex subsections
        "99 CFR 999.999",                  # Invalid title
        "42 482.41",                       # Missing CFR (error tolerance test)
        "21 CFE 201.100",                  # Misspelled CFR (error tolerance test)
        "40-1501.3",                       # Wrong separator (error tolerance test)
        "29 USC 1910.95",                  # Confused with USC (error tolerance test)
        "invalid cfr citation"             # Complete invalid
    ]
    
    class MockValidator(CFRValidatorMixin):
        def __init__(self):
            self.db_path = "legal_knowledge.db"
            # Simulate legal_db with get_connection method
            class MockDB:
                def get_connection(self):
                    return sqlite3.connect("legal_knowledge.db")
            self.legal_db = MockDB()
        
        async def test_single_citations(self):
            print("=== Single Citation Validation Tests ===")
            for citation in test_citations:
                print(f"\nTesting: {citation}")
                result = await self.validate_cfr_citation_advanced(citation)
                print(f"Valid: {result['valid']}")
                print(f"Likely Real: {result['likely_real']}")
                print(f"Confidence: {result['confidence']}")
                print(f"Analysis: {result['analysis']}")
                
                if 'database_verified' in result:
                    print(f"Database Verified: {result['database_verified']}")
                
                if 'correction_suggestions' in result and result['correction_suggestions']:
                    print(f"Suggestions: {result['correction_suggestions']}")
                
                if 'parsed_components' in result:
                    print(f"Standard Citation: {result['parsed_components']['full_citation']}")
        
        async def test_bulk_validation(self):
            print("\n\n=== Bulk Validation Test ===")
            bulk_citations = test_citations[:5]  # Test first 5
            
            start_time = asyncio.get_event_loop().time()
            results = await self.validate_cfr_citations_bulk(bulk_citations)
            end_time = asyncio.get_event_loop().time()
            
            print(f"Validated {len(bulk_citations)} citations in {end_time - start_time:.2f} seconds")
            for i, result in enumerate(results):
                print(f"{i+1}. {bulk_citations[i]} -> Valid: {result['valid']}, Confidence: {result['confidence']}")
        
        async def test_cache_performance(self):
            print("\n\n=== Cache Performance Test ===")
            
            # Test same citations multiple times
            test_citation = "42 CFR 482.41"
            
            # First run (no cache)
            start_time = asyncio.get_event_loop().time()
            await self.validate_cfr_citation_advanced(test_citation)
            first_run_time = asyncio.get_event_loop().time() - start_time
            
            # Second run (with cache)
            start_time = asyncio.get_event_loop().time()
            await self.validate_cfr_citation_advanced(test_citation)
            second_run_time = asyncio.get_event_loop().time() - start_time
            
            print(f"First run: {first_run_time:.4f}s")
            print(f"Second run (cached): {second_run_time:.4f}s")
            print(f"Cache speedup: {first_run_time/second_run_time:.1f}x")
            print(f"Cache stats: {get_cache_stats()}")
    
    # Run all tests
    async def run_all_tests():
        validator = MockValidator()
        await validator.test_single_citations()
        await validator.test_bulk_validation()
        await validator.test_cache_performance()
    
    # Execute tests
    asyncio.run(run_all_tests())
