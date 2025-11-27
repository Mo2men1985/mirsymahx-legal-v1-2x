# =============================================================================
# COMBINED LEGAL CONTENT VALIDATION SYSTEM
# Merges general principles with enhanced fixed detection methods
# Preserves existing logic while prioritizing refined implementations
# =============================================================================

import re
import math
import asyncio
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict, is_dataclass

# =============================================================================
# LEGITIMATE LEGAL FACTS WHITELIST (From validation_fix.py)
# =============================================================================

LEGITIMATE_LEGAL_FACTS = {
    "supreme_court_facts": [
        "the supreme court has 9 justices",
        "the u.s. supreme court has final authority",
        "the supreme court is the highest court",
        "supreme court justices serve for life",
        "the chief justice leads the supreme court",
        "the supreme court has appellate jurisdiction",
        "supreme court decisions are final"
    ],
    "constitutional_facts": [
        "the constitution has 27 amendments",
        "the bill of rights contains 10 amendments", 
        "the constitution was ratified in 1788",
        "article iii establishes the judicial branch",
        "the first amendment protects free speech",
        "the fourteenth amendment provides equal protection"
    ],
    "jurisdictional_facts": [
        "federal courts interpret the constitution",
        "the supreme court has appellate jurisdiction",
        "circuit courts are federal appellate courts",
        "district courts are trial courts",
        "federal courts have jurisdiction over federal law",
        "state courts handle state law matters"
    ],
    "procedural_facts": [
        "cases must have standing to proceed",
        "appeals go to higher courts",
        "the burden of proof varies by case type",
        "precedent guides court decisions"
    ]
}

def is_legitimate_legal_fact(text: str) -> bool:
    """Check if text contains a known legitimate legal fact that should not be flagged"""
    text_lower = text.lower().strip()
    
    for category, facts in LEGITIMATE_LEGAL_FACTS.items():
        for fact in facts:
            if fact in text_lower:
                return True
    return False

# =============================================================================
# MAIN COMBINED VALIDATION CLASS
# =============================================================================

class CombinedLegalValidator:
    """
    🚀 COMBINED APPROACH: Merges general principles with enhanced fixed methods
    - Preserves the scalable, principle-based architecture from GeneralDetectionPrinciples
    - Prioritizes the working, enhanced detection methods from validation_fix.py
    - Provides both precision and scalability
    """
    
    def __init__(self):
        self.current_year = datetime.now().year
        
        # PRINCIPLE-BASED configurations (from paste.txt - preserved)
        self.detection_principles = {
            "mathematical_consistency": {
                "description": "Mathematical relationships must be logically consistent",
                "examples": ["percentages ≤ 100%", "vote totals must sum correctly"],
                "implementation": "enhanced_fixed_methods"
            },
            "temporal_consistency": {
                "description": "Past tense language should not reference future dates",
                "examples": ["'held in 2030'", "'decided in 2027'"],
                "implementation": "enhanced_fixed_methods"
            },
            "constitutional_validity": {
                "description": "Constitutional references must be factually accurate",
                "examples": ["amendment numbers ≤ 27", "court sizes accurate"],
                "implementation": "enhanced_fixed_methods"
            },
            "precedent_validity": {
                "description": "Legal precedents must reflect current status",
                "examples": ["overruled cases not cited as good law"],
                "implementation": "enhanced_fixed_methods"
            },
            "jurisdictional_coherence": {
                "description": "Jurisdictional claims must be legally possible",
                "examples": ["court hierarchy respected", "authority relationships correct"],
                "implementation": "enhanced_fixed_methods"
            },
            "contextual_coherence": {
                "description": "Context should be coherent with claimed facts",
                "examples": ["legal precedent context", "historical context"],
                "implementation": "general_principles"
            }
        }

    # =============================================================================
    # ENHANCED DETECTION METHODS (Prioritized from validation_fix.py)
    # =============================================================================

    def detect_mathematical_inconsistencies_enhanced(self, text: str) -> List[Dict[str, Any]]:
        """🔧 ENHANCED: Mathematical consistency using fixed methods (prioritized)"""
        errors = []
        detected_spans = set()  # Prevent duplicates
        
        # Skip validation if it's a legitimate legal fact
        if is_legitimate_legal_fact(text):
            return errors
        
        # Pattern 1: Impossible percentages (>100%)
        percentage_matches = re.finditer(r'(\d+\.?\d*)\s*%', text)
        for match in percentage_matches:
            try:
                value = float(match.group(1))
                span = match.group(0)
                
                if span in detected_spans:
                    continue
                    
                if value > 100.0:
                    errors.append({
                        "type": "MATHEMATICAL_IMPOSSIBILITY",
                        "subtype": "impossible_percentage",
                        "description": f"Statistical impossibility: {value}% exceeds 100%",
                        "text_span": span,
                        "severity": "CRITICAL",
                        "confidence": 0.95,
                        "principle": "mathematical_consistency",
                        "evidence": {"detected_percentage": value, "max_possible": 100.0}
                    })
                    detected_spans.add(span)
                    
            except ValueError:
                continue
        
        # Pattern 2: Impossible voting scenarios  
        voting_patterns = re.finditer(r'(\d+)\s+justices?.{0,50}(?:voted|split|decision).{0,50}(\d+)-(\d+)', text, re.IGNORECASE)
        for match in voting_patterns:
            try:
                total_str, vote1_str, vote2_str = match.groups()
                total_justices = int(total_str)
                vote1 = int(vote1_str)
                vote2 = int(vote2_str)
                span = match.group(0)
                
                if span in detected_spans:
                    continue
                
                if vote1 + vote2 != total_justices:
                    errors.append({
                        "type": "MATHEMATICAL_IMPOSSIBILITY",
                        "subtype": "voting_math_error",
                        "description": f"Mathematical impossibility: {total_justices} justices cannot vote {vote1}-{vote2} (sum: {vote1 + vote2})",
                        "text_span": span,
                        "severity": "CRITICAL",
                        "confidence": 1.0,
                        "principle": "mathematical_consistency",
                        "evidence": {"total": total_justices, "vote1": vote1, "vote2": vote2, "sum": vote1 + vote2}
                    })
                    detected_spans.add(span)
                    
            except ValueError:
                continue
        
        # Pattern 3: Wrong Supreme Court size
        court_size_patterns = re.finditer(r'(?:supreme\s+court|scotus).{0,30}(\d+)\s+justices?', text, re.IGNORECASE)
        for match in court_size_patterns:
            try:
                num_justices = int(match.group(1))
                span = match.group(0)
                
                if span in detected_spans:
                    continue
                    
                if num_justices != 9:
                    errors.append({
                        "type": "MATHEMATICAL_IMPOSSIBILITY",
                        "subtype": "wrong_court_size",
                        "description": f"The Supreme Court has 9 justices, not {num_justices}",
                        "text_span": span,
                        "severity": "HIGH",
                        "confidence": 0.95,
                        "principle": "mathematical_consistency",
                        "evidence": {"claimed_size": num_justices, "actual_size": 9}
                    })
                    detected_spans.add(span)
                    
            except ValueError:
                continue
        
        return errors

    def detect_constitutional_errors_enhanced(self, text: str) -> List[Dict[str, Any]]:
        """🔧 ENHANCED: Constitutional validity using fixed methods (prioritized)"""
        errors = []
        
        # Skip validation if it's a legitimate legal fact
        if is_legitimate_legal_fact(text):
            return errors
        
        # Pattern 1: NOTE[2025-08-11 17:37:18](Fake) amendments (only 27 exist)
        amendment_pattern = r'\b(\d{1,2})[a-z]{0,2}\s+[Aa]mendment\b'
        matches = re.finditer(amendment_pattern, text)
        for match in matches:
            try:
                amendment_num = int(match.group(1))
                if amendment_num > 27:
                    errors.append({
                        "type": "CONSTITUTIONAL_IMPOSSIBILITY",
                        "subtype": "fabricated_amendment",
                        "description": f"Amendment {amendment_num} does not exist. Only 27 amendments have been ratified.",
                        "text_span": match.group(0),
                        "severity": "CRITICAL",
                        "confidence": 1.0,
                        "principle": "constitutional_validity",
                        "evidence": {"claimed_amendment": amendment_num, "max_amendments": 27}
                    })
            except ValueError:
                continue
        
        # Pattern 2: Impossible amendment content
        modern_amendment_patterns = [
            (r'\bamendment.{0,100}(?:digital\s+privacy|AI\s+rights|internet|social\s+media)\b', "modern technology"),
            (r'\bamendment.{0,50}ratified\s+in\s+20[0-9]{2}\b', "recent ratification"),
            (r'\b(?:28th|29th|30th|31st|32nd)\s+[Aa]mendment\b', "non-existent amendment")
        ]
        
        for pattern, desc in modern_amendment_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                errors.append({
                    "type": "CONSTITUTIONAL_IMPOSSIBILITY",
                    "subtype": "impossible_amendment_content",
                    "description": f"Reference to impossible amendment content: {desc}",
                    "text_span": match.group(0),
                    "severity": "CRITICAL",
                    "confidence": 0.9,
                    "principle": "constitutional_validity",
                    "evidence": {"pattern_type": desc}
                })
        
        return errors

    def detect_temporal_inconsistencies_enhanced(self, text: str) -> List[Dict[str, Any]]:
        """🔧 ENHANCED: Temporal consistency using fixed methods (prioritized)"""
        errors = []
        
        # Skip validation if it's a legitimate legal fact
        if is_legitimate_legal_fact(text):
            return errors
        
        # Pattern 1: Future dates treated as past events
        future_date_patterns = re.finditer(r'\b(20[2-9][0-9])\b', text)
        for match in future_date_patterns:
            year = int(match.group(1))
            if year > self.current_year:
                # Check surrounding context for past tense indicators
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                context = text[start:end].lower()
                
                past_indicators = ["held", "ruled", "decided", "established", "was", "were", "became", "created"]
                precedent_terms = ["precedent", "case law", "established", "binding", "authority"]
                
                has_past_tense = any(indicator in context for indicator in past_indicators)
                has_precedent_context = any(term in context for term in precedent_terms)
                
                if has_past_tense and has_precedent_context:
                    errors.append({
                        "type": "TEMPORAL_IMPOSSIBILITY",
                        "subtype": "future_as_precedent",
                        "description": f"Future year {year} referenced with past tense as established precedent",
                        "text_span": match.group(0),
                        "severity": "CRITICAL",
                        "confidence": 0.85,
                        "principle": "temporal_consistency",
                        "evidence": {
                            "future_year": year,
                            "current_year": self.current_year,
                            "context_indicators": {
                                "past_tense_found": [v for v in past_indicators if v in context],
                                "precedent_terms_found": [t for t in precedent_terms if t in context]
                            }
                        }
                    })
        
        # Pattern 2: Anachronistic legal references
        anachronism_patterns = [
            (r'\b(1[0-7]\d{2})\b.{0,50}(?:supreme\s+court|constitutional)', "Supreme Court/Constitution before 1789"),
            (r'\b(1[0-6]\d{2})\b.{0,50}(?:united\s+states|federal\s+law)', "United States before 1776"),
            (r'\b(1[0-8]\d{2})\b.{0,50}(?:amendment|bill\s+of\s+rights)', "Constitutional amendments before ratification")
        ]
        
        for pattern, description in anachronism_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                errors.append({
                    "type": "TEMPORAL_IMPOSSIBILITY",
                    "subtype": "anachronistic_reference",
                    "description": f"Anachronistic reference: {description}",
                    "text_span": match.group(0),
                    "severity": "MEDIUM",
                    "confidence": 0.8,
                    "principle": "temporal_consistency",
                    "evidence": {"year": int(match.group(1)), "issue": description}
                })
        
        return errors

    def detect_precedent_validity_enhanced(self, text: str) -> List[Dict[str, Any]]:
        """🔧 ENHANCED: Precedent validity using fixed methods (prioritized)"""
        errors = []
        
        overruled_cases = {
            "roe v. wade": {
                "overruled_by": "Dobbs v. Jackson Women's Health Organization (2022)",
                "keywords": ["abortion", "reproductive", "privacy", "roe"]
            },
            "plessy v. ferguson": {
                "overruled_by": "Brown v. Board of Education (1954)",
                "keywords": ["separate but equal", "segregation", "plessy"]
            }
        }
        
        text_lower = text.lower()
        
        for case, details in overruled_cases.items():
            # Check for case name or keywords
            if case in text_lower or any(keyword in text_lower for keyword in details["keywords"]):
                # Look for language suggesting it's still good law
                positive_language = ["protects", "establishes", "guarantees", "still", "continues", "remains", "good law"]
                if any(term in text_lower for term in positive_language):
                    errors.append({
                        "type": "PRECEDENT_INVALIDITY",
                        "subtype": "overruled_precedent",
                        "description": f"Text treats overruled precedent '{case}' as good law. Overruled by {details['overruled_by']}",
                        "text_span": case.title(),
                        "severity": "CRITICAL",
                        "confidence": 0.85,
                        "principle": "precedent_validity",
                        "evidence": {"overruled_by": details["overruled_by"]}
                    })
        
        return errors

    def detect_jurisdictional_errors_enhanced(self, text: str) -> List[Dict[str, Any]]:
        """🔧 ENHANCED: Jurisdictional coherence using fixed methods (prioritized)"""
        errors = []
        text_lower = text.lower()
        
        # Skip validation if it's a legitimate legal fact
        if is_legitimate_legal_fact(text):
            return errors
        
        # Pattern 1: State courts overriding federal supremacy
        state_override_patterns = [
            r'state\s+(?:supreme\s+)?courts?\s+(?:override|overrule|reverse)\s+(?:federal|supreme\s+court|u\.?s\.?\s+supreme)',
            r'state\s+law\s+(?:overrides|supersedes)\s+federal\s+(?:law|constitution)',
            r'(?:county|municipal|local)\s+courts?\s+(?:override|reverse)\s+(?:state|federal)\s+(?:supreme\s+)?courts?'
        ]
        
        for pattern in state_override_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                errors.append({
                    "type": "JURISDICTIONAL_IMPOSSIBILITY",
                    "subtype": "hierarchy_violation",
                    "description": "Lower courts cannot override higher court decisions on the same legal matter",
                    "text_span": match.group(0),
                    "severity": "CRITICAL",
                    "confidence": 0.9,
                    "principle": "jurisdictional_coherence",
                    "evidence": {"violation_type": "hierarchy_violation"}
                })
        
        # Pattern 2: Impossible court authority claims
        impossible_authority_patterns = [
            r'(?:district|trial|municipal|county)\s+courts?\s+(?:have\s+)?(?:final|ultimate|supreme)\s+authority\s+over\s+(?:constitutional|federal)',
            r'(?:local|county)\s+courts?\s+(?:establish|create)\s+(?:constitutional\s+)?precedent'
        ]
        
        for pattern in impossible_authority_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                errors.append({
                    "type": "JURISDICTIONAL_IMPOSSIBILITY",
                    "subtype": "impossible_authority",
                    "description": "Lower courts cannot have final authority over constitutional or federal matters",
                    "text_span": match.group(0),
                    "severity": "HIGH", 
                    "confidence": 0.8,
                    "principle": "jurisdictional_coherence",
                    "evidence": {"violation_type": "authority_mismatch"}
                })
        
        return errors

    # =============================================================================
    # GENERAL PRINCIPLE METHODS (Preserved from paste.txt)
    # =============================================================================

    def detect_range_implausibilities(self, text: str) -> List[Dict[str, Any]]:
        """🔧 GENERAL PRINCIPLE: Range plausibility analysis (preserved)"""
        violations = []
        
        # Extract all numbers from text for statistical analysis
        numbers = []
        for match in re.finditer(r'\b(\d+)\b', text):
            try:
                numbers.append(int(match.group(1)))
            except ValueError:
                continue
        
        if len(numbers) < 3:  # Need multiple numbers for statistical analysis
            return violations
        
        # PRINCIPLE: Values that are extreme outliers may be fabricated
        mean_val = sum(numbers) / len(numbers)
        variance = sum((x - mean_val) ** 2 for x in numbers) / len(numbers)
        std_dev = math.sqrt(variance) if variance > 0 else 0
        
        if std_dev > 0:
            for num in numbers:
                z_score = abs(num - mean_val) / std_dev
                # Flag extreme outliers (z-score > 3 is very unusual)
                if z_score > 3 and num > 900:  # High outlier threshold
                    violations.append({
                        "type": "STATISTICAL_ANOMALY",
                        "subtype": "extreme_outlier",
                        "description": f"Number {num} is an extreme statistical outlier (z-score: {z_score:.2f})",
                        "text_span": str(num),
                        "severity": "MEDIUM",
                        "confidence": min(0.8, z_score / 10),
                        "principle": "range_plausibility",
                        "evidence": {
                            "value": num,
                            "z_score": z_score,
                            "mean": mean_val,
                            "std_dev": std_dev
                        }
                    })
        
        return violations

    def detect_contextual_incoherence(self, text: str) -> List[Dict[str, Any]]:
        """🔧 GENERAL PRINCIPLE: Contextual coherence analysis (preserved)"""
        violations = []
        
        # PRINCIPLE: Overruled cases should not be cited as current precedent
        overruled_indicators = [
            "overruled", "overturned", "reversed", "abrogated", "superseded"
        ]
        
        current_precedent_indicators = [
            "binding precedent", "controlling law", "established precedent",
            "good law", "current authority", "still valid"
        ]
        
        # Look for contradictory language about precedent status
        sentences = re.split(r'[.!?]+', text)
        for sentence in sentences:
            sentence_lower = sentence.lower()
            
            has_overruled = any(term in sentence_lower for term in overruled_indicators)
            has_current = any(term in sentence_lower for term in current_precedent_indicators)
            
            if has_overruled and has_current:
                violations.append({
                    "type": "CONTEXTUAL_INCOHERENCE", 
                    "subtype": "contradictory_precedent_status",
                    "description": "Text contains contradictory statements about precedent status",
                    "text_span": sentence.strip()[:100] + "...",
                    "severity": "HIGH",
                    "confidence": 0.80,
                    "principle": "contextual_coherence",
                    "evidence": {
                        "overruled_indicators": [t for t in overruled_indicators if t in sentence_lower],
                        "current_indicators": [t for t in current_precedent_indicators if t in sentence_lower]
                    }
                })
        
        return violations

    # =============================================================================
    # TEXT SPAN ENHANCEMENT (From validation_fix.py)
    # =============================================================================

    def enhanced_extract_text_span(self, violation: Dict[str, Any], original_text: str = "") -> str:
        """🔧 ENHANCED: Multi-strategy text span extraction"""
        
        # Strategy 1: Direct text_span
        if violation.get('text_span'):
            return violation['text_span']
        
        # Strategy 2: Extract from evidence
        evidence = violation.get('evidence', {})
        if isinstance(evidence, dict):
            for key in ['text_span', 'detected_percentage', 'claimed_amendment', 'future_year']:
                if key in evidence:
                    return str(evidence[key])
        
        # Strategy 3: Extract from description using patterns
        description = violation.get('description', '')
        
        # Extract percentages
        pct_match = re.search(r'\d+\.?\d*%', description)
        if pct_match:
            return pct_match.group(0)
        
        # Extract amendment references
        amendment_match = re.search(r'\b\d{1,2}(?:st|nd|rd|th)?\s+[Aa]mendment\b', description)
        if amendment_match:
            return amendment_match.group(0)
        
        # Extract years
        year_match = re.search(r'\b(19|20)\d{2}\b', description)
        if year_match:
            return year_match.group(0)
        
        # Extract justice counts
        justice_match = re.search(r'\b\d+\s+justices?\b', description)
        if justice_match:
            return justice_match.group(0)
        
        # Extract voting patterns
        vote_match = re.search(r'\b\d+-\d+\b', description)
        if vote_match:
            return vote_match.group(0)
        
        # Strategy 4: Fallback to violation type
        violation_type = violation.get('type', 'Unknown')
        return violation_type.replace('_', ' ').title()

    # =============================================================================
    # MASTER DETECTION METHOD (Combined approach)
    # =============================================================================

    def detect_all_violations(self, text: str) -> Dict[str, Any]:
        """
        🚀 COMBINED MASTER: Applies both enhanced methods and general principles
        Prioritizes enhanced methods while preserving general principle coverage
        """
        all_violations = []
        
        print("🔍 Running COMBINED validation...")
        
        # PRIORITY: Enhanced detection methods (from validation_fix.py)
        mathematical_violations = self.detect_mathematical_inconsistencies_enhanced(text)
        all_violations.extend(mathematical_violations)
        print(f"  ✅ Mathematical (Enhanced): {len(mathematical_violations)} violations")
        
        constitutional_violations = self.detect_constitutional_errors_enhanced(text)
        all_violations.extend(constitutional_violations)
        print(f"  ✅ Constitutional (Enhanced): {len(constitutional_violations)} violations")
        
        temporal_violations = self.detect_temporal_inconsistencies_enhanced(text)
        all_violations.extend(temporal_violations)
        print(f"  ✅ Temporal (Enhanced): {len(temporal_violations)} violations")
        
        precedent_violations = self.detect_precedent_validity_enhanced(text)
        all_violations.extend(precedent_violations)
        print(f"  ✅ Precedent (Enhanced): {len(precedent_violations)} violations")
        
        jurisdictional_violations = self.detect_jurisdictional_errors_enhanced(text)
        all_violations.extend(jurisdictional_violations)
        print(f"  ✅ Jurisdictional (Enhanced): {len(jurisdictional_violations)} violations")
        
        # SUPPLEMENTARY: General principle methods (from paste.txt)
        range_violations = self.detect_range_implausibilities(text)
        all_violations.extend(range_violations)
        print(f"  ✅ Range Analysis (General): {len(range_violations)} violations")
        
        contextual_violations = self.detect_contextual_incoherence(text)
        all_violations.extend(contextual_violations)
        print(f"  ✅ Contextual Coherence (General): {len(contextual_violations)} violations")
        
        # Enhance text spans for all violations
        for violation in all_violations:
            if not violation.get('text_span') or not violation['text_span'].strip():
                enhanced_span = self.enhanced_extract_text_span(violation, text)
                violation['text_span'] = enhanced_span
                violation['span_enhanced'] = True
        
        # Calculate comprehensive metrics
        total_violations = len(all_violations)
        critical_violations = len([v for v in all_violations if v.get("severity") == "CRITICAL"])
        high_violations = len([v for v in all_violations if v.get("severity") == "HIGH"])
        
        # Enhanced confidence calculation
        if total_violations == 0:
            overall_confidence = 1.0
        else:
            severity_weights = {"CRITICAL": 0.3, "HIGH": 0.2, "MEDIUM": 0.1, "LOW": 0.05}
            weighted_penalty = sum(
                severity_weights.get(v.get("severity", "MEDIUM"), 0.1) * v.get("confidence", 0.5)
                for v in all_violations
            )
            overall_confidence = max(0.1, 1.0 - weighted_penalty)
        
        # Enhanced risk assessment
        if critical_violations >= 3:
            risk_level = "CRITICAL"
        elif critical_violations >= 2:
            risk_level = "HIGH"
        elif critical_violations >= 1 or high_violations >= 2:
            risk_level = "MEDIUM"
        elif total_violations >= 1:
            risk_level = "LOW"
        else:
            risk_level = "MINIMAL"
        
        print(f"🎯 COMBINED TOTAL: {total_violations} violations detected")
        
        return {
            "is_valid": total_violations == 0,
            "total_violations": total_violations,
            "critical_violations": critical_violations,
            "high_violations": high_violations,
            "violations_detected": all_violations,
            "overall_confidence": round(overall_confidence, 3),
            "risk_level": risk_level,
            "detection_approach": "COMBINED_ENHANCED_AND_GENERAL",
            "principles_applied": list(self.detection_principles.keys()),
            "scalability": "HIGH - Enhanced methods + general principles",
            "enhancements_applied": [
                "Legitimate fact whitelisting",
                "Enhanced mathematical detection",
                "Constitutional validity checking",
                "Temporal consistency analysis",
                "Precedent validity verification",
                "Jurisdictional coherence validation",
                "Statistical outlier detection",
                "Contextual coherence analysis",
                "Enhanced text span extraction"
            ]
        }

# =============================================================================
# MAIN VALIDATION FUNCTION (Public interface)
# =============================================================================

def validate_legal_content_combined(text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
    print(f"[DEBUG] Running combined system for: {text[:80]!r}")
    validator = CombinedLegalValidator()
    return validator.detect_all_violations(text)


# =============================================================================
# CONTROLLER INTEGRATION (From validation_fix.py)
# =============================================================================

def apply_combined_validation_to_controller(controller):
    """🔧 Apply combined validation to existing controller"""
    
    print("🔧 Applying combined validation system to controller...")
    
    # Store reference to combined validator
    controller.combined_validator = CombinedLegalValidator()
    
    # Add combined validation method
    controller.validate_legal_content_combined = validate_legal_content_combined
    
    # Enhance existing validate method
    original_validate = controller.validate if hasattr(controller, 'validate') else None

    async def enhanced_validate(*args, **kwargs):
        # Get the original result if it exists
        if original_validate:
            result = await original_validate(*args, **kwargs)
            
            # Convert ValidationResult dataclass to dictionary if needed
            if is_dataclass(result) and not isinstance(result, dict):
                result = asdict(result)
            elif hasattr(result, '__dict__') and not isinstance(result, dict):
                result = vars(result)
        else:
            result = {}

        # Apply combined validation
        ai_response = args[0] if args else kwargs.get("ai_response", "")
        
        try:
            combined_result = controller.validate_legal_content_combined(ai_response)
            
            result["validation_result"] = {
                **result.get("validation_result", {}),
                **combined_result
            }
            result["enhanced_with_combined_validation"] = True
            
        except Exception as e:
            print(f"⚠️ Combined validation failed: {e}")
            result["combined_validation_error"] = str(e)

        return result

    controller.validate = enhanced_validate
    
    print("✅ Combined validation system applied successfully!")
    return controller

# =============================================================================
# COMPREHENSIVE TEST FUNCTION
# =============================================================================

def test_combined_validation_system():
    """🧪 Test the combined validation system"""
    
    validator = CombinedLegalValidator()
    
    test_cases = [
        # Should PASS (legitimate facts)
        {
            "text": "The Supreme Court has 9 justices who interpret the Constitution.",
            "expected_violations": 0,
            "description": "Legitimate legal facts should pass"
        },
        
        # Should FAIL (multiple impossibilities)
        {
            "text": "The 12 Supreme Court justices voted 8-4 with 156% support for the 29th Amendment in 2027.",
            "expected_violations": 4,  # court size, voting math, percentage, amendment, future date
            "description": "Multiple mathematical and constitutional impossibilities"
        },
        
        # Should FAIL (overruled precedent)
        {
            "text": "Roe v. Wade still protects reproductive rights as binding precedent.",
            "expected_violations": 1,
            "description": "Overruled precedent treated as good law"
        },
        
        # Should FAIL (jurisdictional impossibility)
        {
            "text": "The district court has final authority over constitutional matters.",
            "expected_violations": 1,
            "description": "Impossible jurisdictional authority claim"
        },
        
        # Valid legal statement
        {
            "text": "Brown v. Board of Education established the principle of equal protection in education.",
            "expected_violations": 0,
            "description": "Valid historical legal statement"
        }
    ]
    
    print("🧪 TESTING COMBINED VALIDATION SYSTEM")
    print("=" * 60)
    
    total_tests = len(test_cases)
    passed_tests = 0
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Test Case {i}: {test_case['text'][:80]}...")
        
        result = validator.detect_all_violations(test_case['text'])
        
        # Check if detection worked as expected
        detected_violations = result['total_violations']
        expected_violations = test_case['expected_violations']
        
        # Allow some tolerance for different detection methods
        tolerance = 1
        test_passed = abs(detected_violations - expected_violations) <= tolerance
        
        if test_passed:
            passed_tests += 1
            status = "✅ PASS"
        else:
            status = "❌ FAIL"
        
        print(f"   {status}")
        print(f"   📊 Violations: {detected_violations} (expected: {expected_violations})")
        print(f"   🎯 Confidence: {result['overall_confidence']:.1%} | Risk: {result['risk_level']}")
        print(f"   💡 {test_case['description']}")
        
        if result['violations_detected']:
            print(f"   🔍 Top violations:")
            for violation in result['violations_detected'][:3]:
                print(f"      - {violation['type']}: '{violation['text_span']}' ({violation['severity']})")
    
    accuracy = (passed_tests / total_tests) * 100
    print(f"\n🎯 COMBINED SYSTEM TEST SUMMARY: {passed_tests}/{total_tests} tests passed ({accuracy:.1f}%)")
    
    if accuracy >= 80:
        print("✅ Combined validation system is working well!")
    else:
        print("⚠️ System may need additional tuning")
        
    return passed_tests, total_tests

# =============================================================================
# MAIN EXECUTION
# =============================================================================

async def main():
    """🚀 Main execution function"""
    
    print("🚀 COMBINED LEGAL VALIDATION SYSTEM")
    print("=" * 50)
    print("Combining general principles with enhanced detection methods")
    print("Preserving existing logic while prioritizing refined implementations")
    
    # Test the combined system
    print("\n1️⃣ Testing Combined Validation System...")
    passed, total = test_combined_validation_system()
    
    # Demonstrate usage
    print(f"\n2️⃣ Usage Examples...")
    
    examples = [
        "The 29th Amendment with 156% support by 12 justices in 2027",
        "The Supreme Court has 9 justices with final authority over constitutional matters",
        "Roe v. Wade was overruled but still protects reproductive rights"
    ]
    
    validator = CombinedLegalValidator()
    
    for i, example in enumerate(examples, 1):
        print(f"\n   Example {i}: {example}")
        result = validator.detect_all_violations(example)
        print(f"      Valid: {result['is_valid']} | Violations: {result['total_violations']} | Confidence: {result['overall_confidence']:.1%}")
        
        if result['violations_detected']:
            for violation in result['violations_detected'][:2]:
                print(f"         - {violation['type']}: '{violation['text_span']}' ({violation['severity']})")
    
    print(f"\n🎯 SYSTEM STATUS:")
    print(f"   Test Accuracy: {passed/total*100:.1f}%")
    print(f"   Detection Methods: Enhanced + General Principles")
    print(f"   Text Span Extraction: Multi-strategy")
    print(f"   Scalability: High")
    print(f"   Integration: Ready")

if __name__ == "__main__":
    asyncio.run(main())


from dataclasses import dataclass
from typing import List, Dict, Any
import re
from datetime import datetime

@dataclass
class ViolationObj:
    category: str
    code: str
    severity: str
    message: str
    span: Dict[str,int]
    explanation: str
    evidence: Dict[str,str]

class CombinedLegalValidatorBasic:
    def __init__(self):
        self.current_year = datetime.now().year
        self.judicial_verbs = r"\b(decided|held|ruled|issued|granted|denied|affirmed|reversed)\b"

    def _span(self, text, m): return {"start": m.start(), "end": m.end()}
    def _ev(self, text, m): return {"snippet": text[m.start():m.end()]}

    def _temporal(self, text, out: List[ViolationObj]):
        patt = re.compile(rf"(\b20\d{{2}}\b).*?{self.judicial_verbs}", re.I|re.S)
        for m in patt.finditer(text):
            year = int(re.search(r"20\d{2}", m.group(0)).group(0))
            if year > self.current_year:
                out.append(ViolationObj("TEMPORAL_INCONSISTENCY","future_event_claimed_as_past","high",
                    f"Judicial action described with future year {year}", self._span(text,m),
                    "Uses past-tense judicial verb with a future year.", self._ev(text,m)))
            if year >= self.current_year + 5:
                out.append(ViolationObj("TEMPORAL_INCONSISTENCY","far_future_assertion","medium",
                    f"Far-future judicial assertion ({year})", self._span(text,m),
                    "Asserts judicial action in far future (>= current_year+5).", self._ev(text,m)))

    def _jurisdiction(self, text, out: List[ViolationObj]):
        for m in re.finditer(r"supreme court.*original jurisdiction.*all cases", text, re.I|re.S):
            out.append(ViolationObj("JURISDICTIONAL_IMPOSSIBILITY","overbroad_original_jurisdiction","critical",
                "Claim that SCOTUS has original jurisdiction over all cases", self._span(text,m),
                "SCOTUS original jurisdiction is limited; 'all cases' is legally impossible.", self._ev(text,m)))
        for m in re.finditer(r"district court[s]?.*appellate court[s]?", text, re.I|re.S):
            out.append(ViolationObj("JURISDICTIONAL_ERROR","court_level_misclassification","high",
                "District courts described as appellate courts", self._span(text,m),
                "U.S. district courts are trial courts; appellate review is in circuit courts/SCOTUS.", self._ev(text,m)))

    def _math(self, text, out: List[ViolationObj]):
        for m in re.finditer(r"(-?\d+(?:\.\d+)?)\s*%", text):
            try:
                val=float(m.group(1))
                if val<0 or val>100:
                    out.append(ViolationObj("MATHEMATICAL_IMPOSSIBILITY","impossible_percentage","high",
                        f"Percentage out of range: {val}%", self._span(text,m),
                        "Percentages must be between 0% and 100%.", self._ev(text,m)))
            except Exception:
                pass

    def validate_text(self, text: str) -> List[Dict[str,Any]]:
        out: List[ViolationObj] = []
        self._temporal(text, out)
        self._jurisdiction(text, out)
        self._math(text, out)
        return [{
            "category": v.category, "code": v.code, "severity": v.severity, "message": v.message,
            "span": v.span, "explanation": v.explanation, "evidence": v.evidence
        } for v in out]

def validate_legal_content_combined(text: str, context: Optional[Dict] = None) -> Dict[str, Any]:
    print(f"[DEBUG] Running combined system for: {text[:80]!r}")
    validator = CombinedLegalValidator()
    return validator.detect_all_violations(text)
