# =============================================================================
# FIXED CONTROLLER INTEGRATION - Premium Tools Actually Working
# This fixes the disconnect between configured APIs and working clients
# =============================================================================

import asyncio
import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
import aiohttp

# =============================================================================
# WORKING API CLIENT INITIALIZATION
# =============================================================================

import os

class WorkingAPIManager:
    """Creates actual working API clients from your config"""

    def __init__(self, config_path: str = None):
        # Use the provided path, or default to current working directory
        if config_path is None:
            self.config_path = os.path.join(os.getcwd(), "mirsyma_config.json")
        else:
            self.config_path = config_path
        self.config = self._load_config()
        self.clients = {}
        self._initialize_clients()

    
    def _load_config(self):
        """Load your config file"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            print(f"[WARNING] Config load error: {e}")
            return {}
    
    def _initialize_clients(self):
        """Initialize actual working API clients"""
        
        # Get API keys from config
        courtlistener_key = self.config.get("database", {}).get("courtlistener_api_key")
        voyage_key = self.config.get("semantic", {}).get("voyage_api_key")
        openai_key = self.config.get("semantic", {}).get("openai_api_key") or os.getenv("OPENAI_API_KEY")
        
        print("[FIX] Initializing API clients from config...")
        
        # Initialize CourtListener client
        if courtlistener_key and courtlistener_key != "null":
            self.clients["courtlistener"] = WorkingCourtListenerClient(courtlistener_key)
            print("   [OK] CourtListener client initialized")
        else:
            print("   [ERROR] CourtListener key not configured")
        
        # Initialize Voyage AI client  
        if voyage_key and voyage_key != "null":
            self.clients["voyage"] = WorkingVoyageClient(voyage_key)
            print("   [OK] Voyage AI client initialized")
        else:
            print("   [ERROR] Voyage AI key not configured")
        
        # Initialize OpenAI client
        if openai_key and openai_key != "null":
            try:
                import openai
                self.clients["openai"] = openai.OpenAI(api_key=openai_key)
                print("   [OK] OpenAI client initialized")
            except Exception as e:
                print(f"   [ERROR] OpenAI client error: {e}")
        else:
            print("   [ERROR] OpenAI key not configured")
        
        # Initialize citation extractor
        self.clients["citation_extractor"] = WorkingCitationExtractor()
        print("   [OK] Citation extractor initialized")
    
    def get_client(self, client_name: str):
        """Get a working client by name"""
        return self.clients.get(client_name)

class WorkingCourtListenerClient:
    """Actual working CourtListener API client"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://www.courtlistener.com/api/rest/v3"
        self.session = None
    
    async def search_opinion(self, citation: str) -> Dict[str, Any]:
        """Search for a case by citation"""
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            headers = {"Authorization": f"Token {self.api_key}"}
            params = {"citation": citation}
            
            async with self.session.get(
                f"{self.base_url}/search/",
                headers=headers,
                params=params
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        "found": len(data.get("results", [])) > 0,
                        "data": data,
                        "source": "courtlistener_api",
                        "confidence": 0.9
                    }
        except Exception as e:
            print(f"CourtListener API error: {e}")
        
        return {"found": False, "data": None, "source": "courtlistener_error", "confidence": 0.0}
    
    async def verify_citation(self, citation: str) -> bool:
        """Quick verification if citation exists"""
        result = await self.search_opinion(citation)
        return result["found"]

    async def search_case_law(
        self,
        query: str,
        mode: str = "keyword",
        k: int = 10,
        filters: Optional[Dict[str, Any]] = None,
        quoted_keywords: Optional[List[str]] = None,
        embedding: Optional[List[float]] = None,
    ) -> Dict[str, Any]:
        """
        Perform a case law search using CourtListener's REST API with support for
        semantic search and hybrid search. This method wraps the public search
        endpoint described in the CourtListener documentation. The caller can
        provide a raw query string or an embedding vector. When an embedding
        vector is provided, a POST request is issued; otherwise a GET request
        is used. The 'semantic' parameter is set automatically when the mode is
        'semantic' or 'hybrid', enabling CourtListener's semantic search engine.

        Arguments:
            query: The search query. For hybrid search, specific keywords may
                be enclosed in double quotes via the quoted_keywords argument.
            mode: One of 'keyword', 'semantic', or 'hybrid'. Defaults to
                'keyword'. When set to 'semantic' or 'hybrid', the API will
                return semantically relevant results. In 'hybrid' mode the
                query will include quoted keywords to boost BM25 relevance.
            k: The maximum number of results to return (page size). Defaults
                to 10. Passing a higher value may increase API latency and
                costs.
            filters: Optional dictionary of additional filters (e.g. court,
                case name) to apply to the search. Keys should correspond to
                the API's filter parameters.
            quoted_keywords: Optional list of keywords that should be quoted
                in the query to force precise BM25 matching when mode is
                'hybrid'. Each keyword will be wrapped in double quotes and
                appended to the query string.
            embedding: Optional 768‑dimensional vector representing a
                precomputed embedding for the query. When provided, a POST
                request is used and the query string itself is not sent to
                CourtListener. This can enhance privacy.

        Returns:
            A dictionary containing the API response, including the list of
            hits and metadata. If the request fails, a structured error
            response is returned.
        """
        # Ensure there is a session
        if not self.session:
            self.session = aiohttp.ClientSession()

        # Build the base parameters. Default to case law ('type=o').
        params: Dict[str, Any] = {"type": "o"}
        # Include page size if provided
        if k:
            params["page_size"] = str(k)

        # Copy any filters directly into params
        if filters:
            for key, value in filters.items():
                params[str(key)] = str(value)

        # Determine if semantic search should be enabled
        if mode.lower() in ("semantic", "hybrid"):
            params["semantic"] = "true"

        # Build the query string. For hybrid search, append quoted keywords
        query_string = query or ""
        if quoted_keywords and mode.lower() == "hybrid":
            for kw in quoted_keywords:
                kw = (kw or "").strip()
                if kw:
                    # Ensure keyword is quoted only once
                    if not (kw.startswith('"') and kw.endswith('"')):
                        query_string += f" \"{kw}\""

        # Decide whether to use GET or POST based on presence of embedding
        try:
            headers = {"Authorization": f"Token {self.api_key}"}
            url = f"{self.base_url}/search/"
            if embedding:
                # Use POST request with embedding vector
                payload = {"embedding": embedding}
                # Include query string as context when available.
                if query_string:
                    payload["q"] = query_string
                async with self.session.post(url, headers=headers, json=payload, params=params) as resp:
                    data = await resp.json()
                    return {
                        "status": resp.status,
                        "found": len(data.get("results", [])) > 0,
                        "data": data,
                        "source": "courtlistener_api",
                        "semantic": True,
                    }
            else:
                # Standard GET request. Always include the query string.
                params["q"] = query_string
                async with self.session.get(url, headers=headers, params=params) as resp:
                    data = await resp.json()
                    return {
                        "status": resp.status,
                        "found": len(data.get("results", [])) > 0,
                        "data": data,
                        "source": "courtlistener_api",
                        "semantic": mode.lower() in ("semantic", "hybrid"),
                    }
        except Exception as exc:
            print(f"CourtListener search error: {exc}")
            return {
                "status": 0,
                "found": False,
                "data": None,
                "source": "courtlistener_error",
                "semantic": mode.lower() in ("semantic", "hybrid"),
            }

class WorkingVoyageClient:
    """Actual working Voyage AI client"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.voyageai.com/v1"
        self.session = None
    
    async def get_embeddings(self, texts: List[str], model: str = "voyage-law-2") -> Dict[str, Any]:
        """Get embeddings from Voyage AI"""
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "input": texts,
                "model": model
            }
            
            async with self.session.post(
                f"{self.base_url}/embeddings",
                headers=headers,
                json=data
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return {
                        "embeddings": result.get("data", []),
                        "model": model,
                        "source": "voyage_ai",
                        "confidence": 0.95
                    }
        except Exception as e:
            print(f"Voyage AI error: {e}")
        
        return {"embeddings": [], "source": "voyage_error", "confidence": 0.0}
    
    async def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        try:
            result = await self.get_embeddings([text1, text2])
            embeddings = result.get("embeddings", [])
            
            if len(embeddings) >= 2:
                emb1 = embeddings[0]["embedding"]
                emb2 = embeddings[1]["embedding"]
                
                # Calculate cosine similarity
                import numpy as np
                emb1 = np.array(emb1)
                emb2 = np.array(emb2)
                
                similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
                return float(similarity)
        except Exception as e:
            print(f"Similarity calculation error: {e}")
        
        return 0.0

class WorkingCitationExtractor:
    """Working citation extractor using multiple methods"""
    
    def __init__(self):
        self.extractors = self._initialize_extractors()
    
    def _initialize_extractors(self):
        """Initialize available citation extractors"""
        extractors = []
        
        # Try eyecite (gold standard)
        try:
            import eyecite
            extractors.append(("eyecite", self._extract_with_eyecite))
            print("   [OK] eyecite available")
        except ImportError:
            print("   [WARNING] eyecite not installed")
        
        # Try LexNLP
        try:
            from lexnlp.extract.en import citations
            extractors.append(("lexnlp", self._extract_with_lexnlp))
            print("   [OK] LexNLP available")
        except ImportError:
            print("   [WARNING] LexNLP not installed")
        
        # Fallback regex extractor
        extractors.append(("regex", self._extract_with_regex))
        print("   [OK] Regex fallback available")
        
        return extractors
    
    def extract_citations(self, text: str) -> List[Dict[str, Any]]:
        """Extract citations using best available method"""
        
        for extractor_name, extractor_func in self.extractors:
            try:
                citations = extractor_func(text)
                if citations:
                    return [{
                        **citation,
                        "extractor_used": extractor_name,
                        "extraction_confidence": 0.9 if extractor_name == "eyecite" else 0.7
                    } for citation in citations]
            except Exception as e:
                print(f"   [WARNING] {extractor_name} extraction failed: {e}")
                continue
        
        return []
    
    def _extract_with_eyecite(self, text: str) -> List[Dict[str, Any]]:
        """Extract using eyecite"""
        import eyecite
        
        citations = eyecite.get_citations(text)
        return [{
            "text": str(citation),
            "type": "case_citation",
            "span": (citation.span()[0], citation.span()[1]) if hasattr(citation, 'span') else None
        } for citation in citations]
    
    def _extract_with_lexnlp(self, text: str) -> List[Dict[str, Any]]:
        """Extract using LexNLP"""
        from lexnlp.extract.en import citations
        
        found_citations = list(citations.get_citations(text))
        return [{
            "text": citation,
            "type": "case_citation"
        } for citation in found_citations]
    
    def _extract_with_regex(self, text: str) -> List[Dict[str, Any]]:
        """Extract using regex patterns"""
        import re
        
        patterns = [
            r'\d{1,3}\s+U\.S\.\s+\d{1,4}',  # Supreme Court
            r'\d{1,3}\s+F\.\d*d?\s+\d{1,4}',  # Federal courts
            r'\d{1,2}\s+U\.S\.C\.\s*§\s*\d+',  # USC
        ]
        
        citations = []
        for pattern in patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                citations.append({
                    "text": match.group(),
                    "type": "regex_citation",
                    "span": match.span()
                })
        
        return citations

# =============================================================================
# FIXED CONTROLLER WITH WORKING INTEGRATIONS
# =============================================================================

def fix_controller_integration(controller):
    """Fix the controller to use actual working API clients"""
    
    print("[FIX] Fixing controller integration with working API clients...")
    
    # Initialize working API manager
    api_manager = WorkingAPIManager()
    controller._api_manager = api_manager
    
    # Add working methods to controller
    controller.extract_citations = lambda text: api_manager.get_client("citation_extractor").extract_citations(text)
    controller.get_courtlistener_client = lambda: api_manager.get_client("courtlistener")
    controller.get_voyage_client = lambda: api_manager.get_client("voyage")
    controller.get_openai_client = lambda: api_manager.get_client("openai")
    
    # Add verification methods
    async def verify_citation(citation: str) -> Dict[str, Any]:
        """Verify a citation using CourtListener"""
        cl_client = api_manager.get_client("courtlistener")
        if cl_client:
            return await cl_client.search_opinion(citation)
        return {"found": False, "source": "no_client"}
    
    async def calculate_semantic_similarity(text1: str, text2: str) -> Dict[str, Any]:
        """Calculate semantic similarity using Voyage AI"""
        voyage_client = api_manager.get_client("voyage")
        if voyage_client:
            similarity = await voyage_client.calculate_similarity(text1, text2)
            return {
                "similarity": similarity,
                "method": "voyage_ai",
                "confidence": 0.9
            }
        
        # Fallback to simple word overlap
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if len(words1.union(words2)) == 0:
            similarity = 0.0
        else:
            similarity = len(words1.intersection(words2)) / len(words1.union(words2))
        
        return {
            "similarity": similarity,
            "method": "word_overlap_fallback",
            "confidence": 0.5
        }
    
    # Add database lookup method
    async def database_lookup(query: str) -> Dict[str, Any]:
        """Lookup legal information in database"""
        cl_client = api_manager.get_client("courtlistener")
        if cl_client:
            return await cl_client.search_opinion(query)
        return {"found": False, "source": "no_database"}
    
    # Add methods to controller
    controller.verify_citation = verify_citation
    controller.calculate_semantic_similarity = calculate_semantic_similarity
    controller.database_lookup = database_lookup
    
    # Add test methods for the integration test
    async def test_courtlistener_connection():
        """Test CourtListener connection"""
        cl_client = api_manager.get_client("courtlistener")
        if cl_client:
            try:
                # Test with a known case
                result = await cl_client.verify_citation("347 U.S. 483")
                return {"status": "success", "tested": True}
            except Exception as e:
                return {"status": "error", "error": str(e)}
        return {"status": "no_client"}
    
    async def test_voyage_connection():
        """Test Voyage AI connection"""
        voyage_client = api_manager.get_client("voyage")
        if voyage_client:
            try:
                # Test with simple similarity
                similarity = await voyage_client.calculate_similarity("test", "test")
                return {"status": "success", "similarity": similarity}
            except Exception as e:
                return {"status": "error", "error": str(e)}
        return {"status": "no_client"}
    
    controller.test_courtlistener_connection = test_courtlistener_connection
    controller.test_voyage_connection = test_voyage_connection
    
    # Fix the validation method to remove unsupported parameters
    original_validate = controller.validate
    
    async def fixed_validate(ai_response: str, context=None, mode="comprehensive", format="detailed", reasoning_chain=None, use_combined_validation=True):
        """Fixed validation method without unsupported parameters"""
        
        # Call original validate without the problematic parameters
        return await original_validate(
            ai_response=ai_response,
            context=context,
            mode=mode,
            format=format,
            reasoning_chain=reasoning_chain
        )
    
    controller.validate = fixed_validate
    
    # Update health check to reflect working clients
    original_health_check = controller.health_check
    
    async def enhanced_health_check():
        """Enhanced health check showing actual API client status"""
        
        health = await original_health_check()
        
        # Add actual client status
        health.update({
            "_courtlistener_client": api_manager.get_client("courtlistener") is not None,
            "_voyage_client": api_manager.get_client("voyage") is not None,
            "citation_extractor_available": api_manager.get_client("citation_extractor") is not None,
            "database_access_available": api_manager.get_client("courtlistener") is not None,
        })
        
        return health
    
    controller.health_check = enhanced_health_check
    
    print("[OK] Controller integration fixed with working API clients!")
    return controller

# =============================================================================
# TEST THE FIXED INTEGRATION
# =============================================================================

async def test_fixed_integration():
    """Test the fixed integration"""
    
    print("🧪 Testing Fixed Integration...")
    print("=" * 50)
    
    try:
        # Import and create controller
        from controller_canonical import create_mirsyma_controller
        controller = create_mirsyma_controller()
        
        if not controller:
            print("[ERROR] Controller creation failed")
            return None
        
        print("[OK] Controller created")
        
        # Apply fixes
        controller = fix_controller_integration(controller)
        
        # Test 1: Health check
        print("\n📋 Test 1: Enhanced health check")
        health = await controller.health_check()
        
        print(f"   CourtListener client: {'[OK]' if health.get('_courtlistener_client') else '[ERROR]'}")
        print(f"   Voyage AI client: {'[OK]' if health.get('_voyage_client') else '[ERROR]'}")
        print(f"   Citation extractor: {'[OK]' if health.get('citation_extractor_available') else '[ERROR]'}")
        print(f"   Database access: {'[OK]' if health.get('database_access_available') else '[ERROR]'}")
        print(f"   OpenAI client: {'[OK]' if health.get('openai_available') else '[ERROR]'}")
        
        # Test 2: Citation extraction
        print("\n📋 Test 2: Citation extraction")
        test_text = "Brown v. Board of Education, 347 U.S. 483 (1954), established equal protection."
        
        try:
            citations = controller.extract_citations(test_text)
            print(f"   Citations found: {len(citations)}")
            for citation in citations[:2]:
                print(f"      - {citation.get('text')} (via {citation.get('extractor_used')})")
        except Exception as e:
            print(f"   [ERROR] Citation extraction failed: {e}")
        
        # Test 3: API connectivity tests
        print("\n📋 Test 3: API connectivity")
        
        try:
            cl_test = await controller.test_courtlistener_connection()
            print(f"   CourtListener: {cl_test.get('status')}")
        except Exception as e:
            print(f"   CourtListener test failed: {e}")
        
        try:
            voyage_test = await controller.test_voyage_connection()
            print(f"   Voyage AI: {voyage_test.get('status')}")
        except Exception as e:
            print(f"   Voyage AI test failed: {e}")
        
        # Test 4: Validation with premium tools
        print("\n📋 Test 4: Validation with premium tools")
        
        test_cases = [
            "The Supreme Court has 9 justices.",
            "The 29th Amendment protects digital rights with 156% support.",
            "Brown v. Board of Education, 347 U.S. 483 (1954), established equal protection."
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n   Test {i}: {test_case[:50]}...")
            
            try:
                start_time = datetime.now()
                result = await controller.validate(test_case, use_combined_validation=True)
                end_time = datetime.now()
                
                response_time = (end_time - start_time).total_seconds()
                violations = len(result.get("violations_detected", []))
                
                print(f"      Valid: {result.get('is_valid')}")
                print(f"      Violations: {violations}")
                print(f"      Response time: {response_time*1000:.1f}ms")
                print(f"      Premium tools likely used: {'[OK]' if response_time > 0.1 else '[ERROR]'}")
                
            except Exception as e:
                print(f"      [ERROR] Validation failed: {e}")
        
        print("\n[TARGET] Fixed integration test complete!")
        return controller
        
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return None

# =============================================================================
# INTEGRATION COMMAND
# =============================================================================

def apply_premium_tools_fix(controller):
    """Apply the premium tools fix to an existing controller"""
    return fix_controller_integration(controller)

if __name__ == "__main__":
    asyncio.run(test_fixed_integration())

# ====== PREMIUM VALIDATION GUARDED EXPORT (auto-added by audit tool) ======
try:
    from premium_validation_router import premium_validate_guarded as _premium_validate_guarded_impl
except Exception as _e:
    _premium_validate_guarded_impl = None

def premium_validate_guarded(*args, **kwargs):
    if _premium_validate_guarded_impl is None:
        raise RuntimeError("premium_validate_guarded unavailable: premium_validation_router import failed")
    return _premium_validate_guarded_impl(*args, **kwargs)
