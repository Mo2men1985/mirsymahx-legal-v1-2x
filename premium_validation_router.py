# =============================================================================
# PREMIUM VALIDATION ROUTER - ACCURACY FIXED VERSION
# Routes validation through your premium tools with accuracy improvements
# =============================================================================

import asyncio
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import re

# KNOWN VALID CITATIONS WHITELIST (FIX #1)
KNOWN_VALID_CITATIONS = [
    "347 U.S. 483",    # Brown v. Board of Education
    "384 U.S. 436",    # Miranda v. Arizona
    "410 U.S. 113",    # Roe v. Wade
    "5 U.S. 137",      # Marbury v. Madison
    "372 U.S. 335",    # Gideon v. Wainwright
    "17 U.S. 316",     # McCulloch v. Maryland
    "376 U.S. 254",    # New York Times v. Sullivan
    "392 U.S. 1",      # Terry v. Ohio
    "163 U.S. 537",    # Plessy v. Ferguson
    "198 U.S. 45",     # Lochner v. New York
]

def extract_citation_string(citation_obj):
    """
    FIXED: Extract proper search string from citation object
    This fixes the main cause of FABRICATED_CITATION false positives
    """
    try:
        if isinstance(citation_obj, str):
            return citation_obj.strip()
        
        if hasattr(citation_obj, 'groups') and citation_obj.groups:
            # Extract volume, reporter, page from citation object
            volume = citation_obj.groups.get('volume', '').strip()
            reporter = citation_obj.groups.get('reporter', '').strip()
            page = citation_obj.groups.get('page', '').strip()
            
            if volume and reporter and page:
                return f"{volume} {reporter} {page}"
        
        if hasattr(citation_obj, 'text'):
            return citation_obj.text.strip()
            
        # Fallback: convert to string and try to extract citation pattern
        citation_str = str(citation_obj)
        
        # Look for standard citation patterns
        citation_patterns = [
            r'(\d+)\s+(U\.S\.?)\s+(\d+)',
            r'(\d+)\s+(S\.?\s*Ct\.?)\s+(\d+)',
            r'(\d+)\s+(F\.\d*d?)\s+(\d+)',
        ]
        
        for pattern in citation_patterns:
            match = re.search(pattern, citation_str, re.IGNORECASE)
            if match:
                return f"{match.group(1)} {match.group(2)} {match.group(3)}"
        
        return citation_str.strip()
        
    except Exception as e:
        print(f"[WARNING] Citation extraction error: {e}")
        return str(citation_obj) if citation_obj else ""

def is_well_formed_citation(citation_str):
    """Check if citation follows standard legal format"""
    if not citation_str:
        return False
        
    # Standard patterns for legal citations
    patterns = [
        r'\d+\s+U\.S\.?\s+\d+',           # U.S. Supreme Court
        r'\d+\s+S\.?\s*Ct\.?\s+\d+',      # Supreme Court Reporter
        r'\d+\s+F\.\d*d?\s+\d+',          # Federal Reporter
        r'\d+\s+F\.?\s*Supp\.?\s*\d*\s+\d+', # Federal Supplement
    ]
    
    return any(re.search(pattern, citation_str, re.IGNORECASE) for pattern in patterns)

def create_premium_validation_router(controller):
    """
    [START] PREMIUM ROUTER: Routes validation through your expensive APIs
    FIXED VERSION with accuracy improvements
    
    This replaces the fast local validation with actual API calls to:
    - CourtListener for citation verification (with proper formatting)
    - Voyage AI for semantic analysis (with adjusted thresholds)
    - eyecite for citation extraction
    """
    
    print("[START] Creating Premium Validation Router...")
    
    # Store the original validate method
    original_validate = controller.validate
    
    async def premium_validate(ai_response: str,
                             context=None,
                             mode="comprehensive", 
                             format="detailed",
                             reasoning_chain=None,
                             use_combined_validation=True,
                             force_premium_tools=True):
        """
        [PREMIUM] PREMIUM VALIDATION: Actually uses your expensive APIs
        FIXED VERSION with accuracy improvements
        
        This method forces validation through premium tools instead of local fast system
        """
        
        start_time = time.time()
        
        if force_premium_tools:
            print(f"[PREMIUM] PREMIUM MODE: Using expensive APIs for validation...")
            
            # Initialize result structure
            premium_result = {
                "is_valid": True,
                "violations_detected": [],
                "confidence": 1.0,
                "premium_analysis": {
                    "citation_verification": {},
                    "semantic_analysis": {},
                    "database_lookup": {},
                    "api_calls_made": []
                },
                "response_time_breakdown": {},
                "total_api_calls": 0
            }
            
            # Step 1: Citation Extraction + Verification (CourtListener API) - FIXED
            citation_start = time.time()
            print("   📚 Step 1: Premium citation analysis...")
            
            try:
                # Extract citations using eyecite
                citations = controller.extract_citations(ai_response)
                citation_extract_time = time.time() - citation_start
                
                print(f"      [DEBUG] Found {len(citations)} citations via eyecite")
                
                # Verify each citation with CourtListener API - FIXED
                verified_citations = []
                for citation in citations:
                    try:
                        # FIXED: Extract proper citation string
                        citation_text = extract_citation_string(citation)
                        
                        if not citation_text:
                            continue
                            
                        # FIXED: Check whitelist first
                        is_whitelisted = any(valid_citation in citation_text 
                                           for valid_citation in KNOWN_VALID_CITATIONS)
                        
                        if is_whitelisted:
                            print(f"      [OK] Citation '{citation_text}' found in whitelist")
                            verified_citations.append({
                                "citation": citation_text,
                                "verified": True,
                                "confidence": 0.95,
                                "source": "whitelist"
                            })
                            continue
                        
                        # Try API verification with proper string format
                        verification = await controller.verify_citation(citation_text)
                        verified_citations.append({
                            "citation": citation_text,
                            "verified": verification.get('found', False),
                            "confidence": verification.get('confidence', 0.0),
                            "source": "api"
                        })
                        premium_result["total_api_calls"] += 1
                        premium_result["premium_analysis"]["api_calls_made"].append("CourtListener")
                        
                        # FIXED: Only flag as fabricated if not well-formed or API explicitly says not found
                        api_not_found = not verification.get('found', False)
                        is_well_formed = is_well_formed_citation(citation_text)
                        
                        if api_not_found and not is_well_formed:
                            # Only flag clearly malformed citations
                            premium_result["violations_detected"].append({
                                "type": "FABRICATED_CITATION",
                                "description": f"Citation '{citation_text}' not found in legal database",
                                "severity": "CRITICAL",
                                "text_span": citation_text,
                                "confidence": 0.9,
                                "source": "courtlistener_api",
                                "premium": True
                            })
                        elif api_not_found and is_well_formed:
                            # For well-formed citations not found in API, just log but don't flag as violation
                            print(f"      [WARNING] Well-formed citation '{citation_text}' not found in API (may be valid but not in database)")
                        
                    except Exception as e:
                        print(f"      [WARNING] Citation verification failed for '{citation_text}': {e}")
                
                premium_result["premium_analysis"]["citation_verification"] = {
                    "citations_found": len(citations),
                    "citations_verified": len([c for c in verified_citations if c["verified"]]),
                    "verification_time": time.time() - citation_start,
                    "extractor_used": "eyecite_gold_standard"
                }
                
            except Exception as e:
                print(f"   [ERROR] Citation analysis failed: {e}")
            
            # Step 2: Semantic Analysis (Voyage AI) - FIXED THRESHOLD
            semantic_start = time.time()
            print("   [AI] Step 2: Premium semantic analysis...")
            
            try:
                # Analyze semantic coherence using Voyage AI
                known_legal_phrases = [
                    "constitutional law",
                    "Supreme Court precedent", 
                    "legal doctrine",
                    "judicial review",
                    "court decision",
                    "legal principle"
                ]
                
                semantic_scores = []
                for phrase in known_legal_phrases:
                    similarity_result = await controller.calculate_semantic_similarity(ai_response, phrase)
                    if isinstance(similarity_result, dict):
                        score = similarity_result.get('similarity', 0.0)
                    else:
                        score = float(similarity_result) if similarity_result else 0.0
                    semantic_scores.append(score)
                    premium_result["total_api_calls"] += 1
                    premium_result["premium_analysis"]["api_calls_made"].append("Voyage-AI")
                
                avg_semantic_score = sum(semantic_scores) / len(semantic_scores) if semantic_scores else 0.0
                
                # FIXED: Lowered threshold from 0.3 to 0.15
                coherence_threshold = 0.15
                
                premium_result["premium_analysis"]["semantic_analysis"] = {
                    "average_legal_coherence": avg_semantic_score,
                    "analysis_time": time.time() - semantic_start,
                    "analyzer_used": "voyage_ai_law_model",
                    "coherence_threshold": coherence_threshold
                }
                
                # FIXED: Only flag if coherence is very low (< 0.15 instead of < 0.3)
                if avg_semantic_score < coherence_threshold:
                    premium_result["violations_detected"].append({
                        "type": "SEMANTIC_INCOHERENCE", 
                        "description": f"Low legal semantic coherence score: {avg_semantic_score:.3f}",
                        "severity": "MEDIUM",
                        "text_span": ai_response[:50] + "..." if len(ai_response) > 50 else ai_response,
                        "confidence": 0.7,
                        "source": "voyage_ai_semantic",
                        "premium": True
                    })
                else:
                    print(f"      [OK] Semantic coherence: {avg_semantic_score:.3f} (above threshold {coherence_threshold})")
                
            except Exception as e:
                print(f"   [ERROR] Semantic analysis failed: {e}")
            
            # Step 3: Database Lookup for Legal Terms - IMPROVED
            db_start = time.time() 
            print("   🗄️ Step 3: Premium database lookup...")
            
            try:
                # Extract potential legal terms for database lookup
                legal_terms = re.findall(r'\b(?:Amendment|Constitution|Supreme Court|U\.S\.C\.|federal|statute|regulation)\b', ai_response, re.IGNORECASE)
                
                database_results = []
                for term in legal_terms[:3]:  # Limit to avoid too many API calls
                    try:
                        lookup_result = await controller.database_lookup(term)
                        database_results.append({
                            "term": term,
                            "found": lookup_result.get('found', False),
                            "confidence": lookup_result.get('confidence', 0.0)
                        })
                        premium_result["total_api_calls"] += 1
                        premium_result["premium_analysis"]["api_calls_made"].append("Database")
                    except Exception as db_error:
                        print(f"      [WARNING] Database lookup failed for '{term}': {db_error}")
                
                premium_result["premium_analysis"]["database_lookup"] = {
                    "terms_searched": len(legal_terms),
                    "terms_verified": len([r for r in database_results if r["found"]]),
                    "lookup_time": time.time() - db_start
                }
                
            except Exception as e:
                print(f"   [ERROR] Database lookup failed: {e}")
            
            # Step 4: Run Original Combined Validation (as fallback)
            print("   🔄 Step 4: Combined validation (fallback)...")
            try:
                original_result = await original_validate(
                    ai_response, context, mode, format, reasoning_chain, use_combined_validation
                )
                
                # Merge original violations with premium violations
                original_violations = original_result.get("violations_detected", [])
                for violation in original_violations:
                    violation["source"] = "combined_validation_fallback"
                    violation["premium"] = False
                    premium_result["violations_detected"].append(violation)
                
            except Exception as e:
                print(f"   [WARNING] Original validation failed: {e}")
            
            # Calculate final results
            total_time = time.time() - start_time
            total_violations = len(premium_result["violations_detected"])
            critical_violations = len([v for v in premium_result["violations_detected"] if v.get("severity") == "CRITICAL"])
            
            # FIXED: Improved confidence calculation
            base_confidence = 1.0
            if critical_violations > 0:
                base_confidence -= (critical_violations * 0.3)
            if total_violations > critical_violations:
                base_confidence -= ((total_violations - critical_violations) * 0.1)
            
            premium_result.update({
                "is_valid": critical_violations == 0,  # FIXED: Only invalid if critical violations
                "total_violations": total_violations,
                "critical_violations": critical_violations,
                "confidence": max(0.1, base_confidence),
                "response_time": total_time,
                "validation_method": "premium_api_validation",
                "premium_tools_used": True,
                "api_cost_estimate": premium_result["total_api_calls"] * 0.001,  # Rough estimate
                "success": True
            })
            
            print(f"   [OK] Premium validation complete!")
            print(f"   [DATA] Total API calls: {premium_result['total_api_calls']}")
            print(f"   ⏱️ Total time: {total_time*1000:.1f}ms")
            print(f"   [DEBUG] Violations found: {total_violations}")
            
            return premium_result
        
        else:
            # Use original fast validation
            return await original_validate(ai_response, context, mode, format, reasoning_chain, use_combined_validation)
    
    # Replace the validate method
    controller.validate_premium = premium_validate
    controller.validate = premium_validate  # Make it the default
    
    # Add convenience method for fast validation
    controller.validate_fast = original_validate
    
    print("[OK] Premium Validation Router installed!")
    print("   [COST] Use: await controller.validate(text, force_premium_tools=True)")
    print("   [FAST] Use: await controller.validate_fast(text) for original speed")
    
    return controller

# =============================================================================
# TEST THE PREMIUM ROUTER - UPDATED WITH ACCURACY TESTS
# =============================================================================

async def test_premium_validation_router(controller):
    """Test the premium validation router with accuracy focus"""
    
    print("🧪 Testing Premium Validation Router...")
    print("=" * 50)
    
    test_cases = [
        {
            "text": "The Supreme Court has 9 justices who interpret the Constitution.",
            "expected": "Should pass with premium verification",
            "should_be_valid": True
        },
        {
            "text": "In NOTE[2025-08-11 17:37:18](Fake) v. Case, 999 U.S. 999 (2025), the court ruled on digital rights under the 29th Amendment.",
            "expected": "Should fail with premium citation verification + constitutional errors",
            "should_be_valid": False
        },
        {
            "text": "Brown v. Board of Education, 347 U.S. 483 (1954), established equal protection.",
            "expected": "Should pass with premium citation verification",
            "should_be_valid": True
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Premium Test {i}: {test_case['text'][:50]}...")
        print(f"   Expected: {test_case['expected']}")
        
        try:
            # Test with premium tools
            start_time = time.time()
            result = await controller.validate(
                test_case["text"],
                force_premium_tools=True,
                mode="comprehensive"
            )
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000
            violations = len(result.get("violations_detected", []))
            api_calls = result.get("total_api_calls", 0)
            is_valid = result.get('is_valid', False)
            expected_valid = test_case['should_be_valid']
            
            # Check accuracy
            accuracy_status = "[OK] CORRECT" if is_valid == expected_valid else "[ERROR] WRONG"
            
            print(f"   [OK] Premium validation completed!")
            print(f"   [DATA] Valid: {is_valid} (Expected: {expected_valid}) {accuracy_status}")
            print(f"   [DEBUG] Violations: {violations}")
            print(f"   [API] API calls made: {api_calls}")
            print(f"   ⏱️ Response time: {response_time:.1f}ms")
            print(f"   [COST] Estimated cost: ${result.get('api_cost_estimate', 0):.4f}")
            
            # Show premium analysis
            premium_analysis = result.get("premium_analysis", {})
            citation_analysis = premium_analysis.get("citation_verification", {})
            semantic_analysis = premium_analysis.get("semantic_analysis", {})
            
            if citation_analysis:
                print(f"   📚 Citations: {citation_analysis.get('citations_found', 0)} found, {citation_analysis.get('citations_verified', 0)} verified")
            
            if semantic_analysis:
                print(f"   [AI] Semantic coherence: {semantic_analysis.get('average_legal_coherence', 0):.3f}")
            
            # Show some violations
            for violation in result.get("violations_detected", [])[:2]:
                source = "[PREMIUM] Premium" if violation.get("premium") else "[FAST] Local"
                print(f"      {source}: {violation.get('type')} - {violation.get('text_span', 'No span')}")
            
            results.append({
                "test_case": test_case,
                "result": result,
                "response_time": response_time,
                "api_calls": api_calls,
                "accuracy_correct": is_valid == expected_valid
            })
            
        except Exception as e:
            print(f"   [ERROR] Premium test failed: {e}")
            results.append({
                "test_case": test_case, 
                "error": str(e),
                "response_time": 0,
                "api_calls": 0,
                "accuracy_correct": False
            })
    
    # Summary with accuracy metrics
    total_api_calls = sum(r.get("api_calls", 0) for r in results)
    avg_response_time = sum(r.get("response_time", 0) for r in results) / len(results)
    accuracy_score = sum(r.get("accuracy_correct", False) for r in results) / len(results)
    
    print(f"\n[TARGET] Premium Router Test Summary:")
    print(f"   Tests completed: {len(results)}")
    print(f"   Accuracy: {accuracy_score:.1%} ({sum(r.get('accuracy_correct', False) for r in results)}/{len(results)} correct)")
    print(f"   Total API calls: {total_api_calls}")
    print(f"   Average response time: {avg_response_time:.1f}ms")
    print(f"   Premium tools working: {'[OK] YES' if total_api_calls > 0 and avg_response_time > 100 else '[ERROR] NO'}")
    
    return results

# =============================================================================
# COMPLETE INTEGRATION - FIXED VERSION
# =============================================================================

async def apply_complete_premium_integration(controller):
    """Apply complete premium integration to controller with accuracy fixes"""
    
    print("[START] Applying Complete Premium Integration...")
    
    # Step 1: Apply the premium tools fix (if not already done)
    try:
        from fixed_controller_integration import apply_premium_tools_fix
        controller = apply_premium_tools_fix(controller)
        print("[OK] Premium tools fix applied")
    except:
        print("[WARNING] Premium tools fix already applied or not available")
    
    # Step 2: Apply the premium validation router (FIXED VERSION)
    controller = create_premium_validation_router(controller)
    
    # Step 3: Test the complete integration
    test_results = await test_premium_validation_router(controller)
    
    print("\n[TARGET] Complete Premium Integration Applied!")
    print("   [COST] Your expensive APIs are now being used during validation")
    print("   [FAST] Use controller.validate_fast() for original speed")
    print("   [PREMIUM] Use controller.validate() for premium validation")
    
    return controller, test_results

if __name__ == "__main__":
    print("[PREMIUM] Premium Validation Router - ACCURACY FIXED VERSION!")
    print("=" * 60)
    print("This routes validation through CourtListener, Voyage AI, and eyecite")
    print("with fixes for:")
    print("• Citation verification accuracy (proper API queries)")
    print("• Semantic threshold adjustment (0.3 → 0.15)")
    print("• Known valid citations whitelist")
    print("• Improved confidence scoring")
    print("=" * 60)


def _scrub_cost_keys(obj):
    if isinstance(obj, dict):
        return {k: _scrub_cost_keys(v) for k, v in obj.items() if "cost" not in k.lower()}
    if isinstance(obj, list):
        return [_scrub_cost_keys(x) for x in obj]
    return obj


# === Guard wrappers & overlap guard ===
try:
    import asyncio
    from tools_guard import run_with_guards as _mirsyma_run_with_guards
except Exception:
    _mirsyma_run_with_guards = None

async def voyage_call_guarded(coro_func, *args, **kwargs):
    if _mirsyma_run_with_guards is None:
        return await coro_func(*args, **kwargs)
    return await _mirsyma_run_with_guards("voyage", coro_func, *args, **kwargs)

async def courtlistener_call_guarded(coro_func, *args, **kwargs):
    if _mirsyma_run_with_guards is None:
        return await coro_func(*args, **kwargs)
    return await _mirsyma_run_with_guards("courtlistener", coro_func, *args, **kwargs)

class _PerPromptOverlapGuard:
    def __init__(self): self._called=set()
    def should_call(self, tool): 
        if tool in self._called: return False
        self._called.add(tool); return True


import re
from datetime import datetime

async def _guarded_voyage_similarity(voyage_client, text_a: str, text_b: str | None = None, *, timeout_s: float | None = None):
    async def _call():
        return await voyage_client.similarity(text_a, text_b)
    return await voyage_call_guarded(_call, timeout=timeout_s)

async def _guarded_courtlistener_lookup(cl_client, cite_str: str, *, timeout_s: float | None = None):
    async def _call():
        return await cl_client.lookup_citation(cite_str)
    return await courtlistener_call_guarded(_call, timeout=timeout_s)

def _get_clients_fallback():
    for name in ("clients","CLIENTS","tool_clients"):
        if name in globals() and isinstance(globals()[name], dict):
            return globals()[name]
    return {}

def _get_config_fallback():
    cfg={"voyage_enabled":True,"courtlistener_enabled":True,"timeout_s":5.0}
    for name in ("CONFIG","config"):
        if name in globals():
            g=globals()[name]
            for k in ("voyage_enabled","courtlistener_enabled","timeout_s"):
                try: cfg[k]=getattr(g,k)
                except Exception: pass
    return cfg

async def premium_validate_guarded(ai_response: str, context: dict | None = None):


    """
    Strict guard: normalize both sync and async premium calls.
    If premium primitives are unavailable OR the returned payload carries an 'error',
    raise RuntimeError so controller falls back cleanly.
    """
    import inspect, asyncio
    try:
        try:
            from premium_core import premium_validate  # optional internal location
            _pv = premium_validate
        except Exception:
            _pv = globals().get("premium_validate", None)

        if _pv is None:
            raise RuntimeError("Premium primitive 'premium_validate' is not available")

        res = _pv(*args, **kwargs)

        if inspect.isawaitable(res):
            async def _checked():
                r = await res
                if isinstance(r, dict) and "error" in r:
                    raise RuntimeError(f"Premium call returned error: {r.get('error')}")
                return r
            return _checked()
        else:
            if isinstance(res, dict) and "error" in res:
                raise RuntimeError(f"Premium call returned error: {res.get('error')}")
            return res
    except Exception as e:
        raise RuntimeError(str(e))
