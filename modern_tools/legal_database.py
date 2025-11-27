# =============================================================================
# Modern Legal Database - CourtListener API + Enhanced SQLite + MirsymaHX Fallback - FIXED
# =============================================================================

import asyncio
import aiohttp
import sqlite3
import logging
import os
from typing import Dict, Any, Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)

class ModernLegalDatabase:
    """
    🏆 Progressive Legal Database Access:
    1. CourtListener API (Best free legal database)
    2. Enhanced MirsymaHX SQLite (Your DB + enhancements)  
    3. Original MirsymaHX (Your original - always works)
    """

    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.backends = self._initialize_backends()
        self.current_backend = self.backends[0] if self.backends else None

    def _initialize_backends(self):
        backends = []

        # 🥇 TIER 1: CourtListener API (Best free legal database)
        api_key = self.config.get('courtlistener_api_key') or os.getenv('COURTLISTENER_API_KEY')
        if api_key:
            try:
                backends.append(CourtListenerBackend(api_key))
                logger.info("✅ Using CourtListener API (BEST legal database)")
            except Exception as e:
                logger.warning(f"⚠️ CourtListener initialization failed: {e}")

        # 🥈 TIER 2: Enhanced MirsymaHX database
        try:
            backends.append(EnhancedMirsymaDatabase(self.config.get('db_path', 'legal_knowledge.db')))
            logger.info("✅ Enhanced MirsymaHX database ready")
        except Exception:
            pass

        # 🛡️ TIER 3: Original MirsymaHX (Always works)
        backends.append(OriginalMirsymaDatabase(self.config.get('db_path', 'legal_knowledge.db')))
        logger.info("🛡️ Original MirsymaHX database ready as fallback")

        return backends

    async def find_citation(self, citation_text: str) -> Optional[Dict[str, Any]]:
        """Progressive fallback across all backends - WIRED TO CONTROLLER"""
        # 🔧 FIXED: Wire to real controller logic
        try:
            from controller_agentic import CompleteRestoredLegalAIController
            controller = CompleteRestoredLegalAIController()
            return await controller.database_lookup(citation_text)
        except ImportError:
            # Fallback to progressive backend approach
            for backend in self.backends:
                try:
                    result = await backend.find_citation(citation_text)
                    if result:
                        result['data_source'] = backend.__class__.__name__
                        return result
                except Exception as e:
                    logger.warning(f"⚠️ {backend.__class__.__name__} failed: {e}")
                    continue

        return None

    async def get_legal_concept_definition(self, concept_name: str) -> Optional[str]:
        """Progressive fallback for legal concepts"""
        for backend in self.backends:
            try:
                if hasattr(backend, 'get_legal_concept_definition'):
                    result = await backend.get_legal_concept_definition(concept_name)
                    if result:
                        return result
            except Exception:
                continue

        return None

class CourtListenerBackend:
    """CourtListener API - combats hallucinations with real legal data"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://www.courtlistener.com/api/rest/v3/"
        self.citation_lookup_url = "https://www.courtlistener.com/api/rest/v3/citation-lookup/"

    async def find_citation(self, citation_text: str) -> Optional[Dict[str, Any]]:
        """Use CourtListener's citation lookup API (designed for AI safety)"""

        headers = {
            'Authorization': f'Token {self.api_key}',
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        data = {'text': citation_text}

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(self.citation_lookup_url, headers=headers, data=data) as response:
                    if response.status == 200:
                        results = await response.json()

                        if results and len(results) > 0:
                            first_result = results[0]

                            if first_result.get('status') == 200:
                                return {
                                    'citation': first_result.get('citation'),
                                    'normalized_citations': first_result.get('normalized_citations', []),
                                    'verified': True,
                                    'confidence': 0.95,
                                    'clusters': first_result.get('clusters', []),
                                    'source': 'courtlistener_api',
                                    'anti_hallucination_verified': True
                                }

                    return None
        except Exception as e:
            logger.error(f"CourtListener API error: {e}")
            return None

    def ping(self) -> bool:
        """Test API connectivity"""
        try:
            import requests
            headers = {'Authorization': f'Token {self.api_key}'}
            response = requests.get(f"{self.base_url}dockets/", headers=headers, params={'page_size': 1})
            return response.status_code == 200
        except:
            return False

class EnhancedMirsymaDatabase:
    """Your SQLite enhanced with modern capabilities"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_database_exists()

    def _ensure_database_exists(self):
        """Ensure database exists and is properly initialized"""
        if not Path(self.db_path).exists():
            logger.info(f"Creating database at {self.db_path}")
            self._initialize_database()

    def _initialize_database(self):
        """Initialize database with comprehensive legal schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Enhanced schema with full-text search and indexing
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS legal_citations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                citation_text TEXT UNIQUE NOT NULL,
                normalized_citation TEXT,
                case_name TEXT,
                court TEXT,
                year INTEGER,
                volume INTEGER,
                reporter TEXT,
                page INTEGER,
                citation_type TEXT,
                verified BOOLEAN DEFAULT FALSE,
                confidence REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS legal_concepts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                concept_name TEXT UNIQUE NOT NULL,
                definition TEXT,
                category TEXT,
                related_citations TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS case_law (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_name TEXT NOT NULL,
                citation TEXT,
                court TEXT,
                year INTEGER,
                summary TEXT,
                holding TEXT,
                precedential_value TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- Create indexes for performance
            CREATE INDEX IF NOT EXISTS idx_citations_text ON legal_citations(citation_text);
            CREATE INDEX IF NOT EXISTS idx_citations_court_year ON legal_citations(court, year);
            CREATE INDEX IF NOT EXISTS idx_concepts_name ON legal_concepts(concept_name);
            CREATE INDEX IF NOT EXISTS idx_case_law_citation ON case_law(citation);
            
            -- Enable full-text search
            CREATE VIRTUAL TABLE IF NOT EXISTS citations_fts USING fts5(
                citation_text, case_name, content='legal_citations', content_rowid='id'
            );
            
            CREATE VIRTUAL TABLE IF NOT EXISTS concepts_fts USING fts5(
                concept_name, definition, content='legal_concepts', content_rowid='id'
            );
        """)
        
        # Populate with essential legal data
        self._populate_initial_data(cursor)
        
        conn.commit()
        conn.close()

    def _populate_initial_data(self, cursor):
        """Populate with essential legal citations and concepts"""
        
        # Essential Supreme Court cases
        landmark_cases = [
            ("Brown v. Board of Education", "347 U.S. 483", "Supreme Court", 1954, "Racial segregation in public schools unconstitutional"),
            ("Miranda v. Arizona", "384 U.S. 436", "Supreme Court", 1966, "Criminal suspects must be informed of rights"),
            ("Roe v. Wade", "410 U.S. 113", "Supreme Court", 1973, "Constitutional right to abortion"),
            ("Marbury v. Madison", "5 U.S. 137", "Supreme Court", 1803, "Established judicial review"),
            ("Gibbons v. Ogden", "22 U.S. 1", "Supreme Court", 1824, "Commerce clause interpretation"),
        ]
        
        for case_name, citation, court, year, summary in landmark_cases:
            cursor.execute("""
                INSERT OR IGNORE INTO legal_citations 
                (citation_text, case_name, court, year, verified, confidence)
                VALUES (?, ?, ?, ?, TRUE, 0.95)
            """, (citation, case_name, court, year))
            
            cursor.execute("""
                INSERT OR IGNORE INTO case_law
                (case_name, citation, court, year, summary, precedential_value)
                VALUES (?, ?, ?, ?, ?, 'High')
            """, (case_name, citation, court, year, summary))
        
        # Essential legal concepts
        legal_concepts = [
            ("Due Process", "Constitutional guarantee of fair treatment through judicial system", "Constitutional Law"),
            ("Equal Protection", "Constitutional principle requiring equal treatment under law", "Constitutional Law"),
            ("Commerce Clause", "Constitutional provision regulating interstate commerce", "Constitutional Law"),
            ("Habeas Corpus", "Legal action requiring person under arrest to be brought before judge", "Criminal Law"),
            ("Stare Decisis", "Legal principle of determining points in litigation according to precedent", "Legal Doctrine"),
        ]
        
        for concept, definition, category in legal_concepts:
            cursor.execute("""
                INSERT OR IGNORE INTO legal_concepts
                (concept_name, definition, category)
                VALUES (?, ?, ?)
            """, (concept, definition, category))

    async def find_citation(self, citation_text: str) -> Optional[Dict[str, Any]]:
        """Enhanced database lookup with full-text search"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Try exact match first
            cursor.execute("""
                SELECT * FROM legal_citations 
                WHERE citation_text = ? OR normalized_citation = ?
            """, (citation_text, citation_text))
            
            result = cursor.fetchone()
            
            # If no exact match, try full-text search
            if not result:
                cursor.execute("""
                    SELECT c.*, rank FROM legal_citations c
                    JOIN citations_fts fts ON c.id = fts.rowid
                    WHERE citations_fts MATCH ?
                    ORDER BY rank LIMIT 1
                """, (citation_text,))
                result = cursor.fetchone()
            
            # If still no match, try partial matching
            if not result:
                cursor.execute("""
                    SELECT * FROM legal_citations 
                    WHERE citation_text LIKE ? OR case_name LIKE ?
                    ORDER BY confidence DESC LIMIT 1
                """, (f"%{citation_text}%", f"%{citation_text}%"))
                result = cursor.fetchone()

            conn.close()

            if result:
                return {
                    'citation': result['citation_text'],
                    'case_name': result['case_name'],
                    'court': result['court'],
                    'year': result['year'],
                    'verified': bool(result['verified']),
                    'confidence': result['confidence'],
                    'source': 'enhanced_mirsyma_db',
                    'details': dict(result)
                }

            return None

        except Exception as e:
            logger.error(f"Enhanced database error: {e}")
            return None

    async def get_legal_concept_definition(self, concept_name: str) -> Optional[str]:
        """Get legal concept definition with fuzzy matching"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Try exact match
            cursor.execute("""
                SELECT definition FROM legal_concepts
                WHERE concept_name = ?
            """, (concept_name,))
            
            result = cursor.fetchone()
            
            # Try full-text search
            if not result:
                cursor.execute("""
                    SELECT c.definition FROM legal_concepts c
                    JOIN concepts_fts fts ON c.id = fts.rowid
                    WHERE concepts_fts MATCH ?
                    ORDER BY rank LIMIT 1
                """, (concept_name,))
                result = cursor.fetchone()
            
            conn.close()
            
            return result['definition'] if result else None
            
        except Exception as e:
            logger.error(f"Concept lookup error: {e}")
            return None

class OriginalMirsymaDatabase:
    """Your original database implementation - PRESERVED EXACTLY"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_basic_database()

    def _ensure_basic_database(self):
        """Ensure basic database structure exists"""
        if not Path(self.db_path).exists():
            conn = sqlite3.connect(self.db_path)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS basic_citations (
                    id INTEGER PRIMARY KEY,
                    citation_text TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            conn.close()

    async def find_citation(self, citation_text: str) -> Optional[Dict[str, Any]]:
        """Your original database logic - minimal but reliable"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM basic_citations 
                WHERE citation_text LIKE ?
            """, (f"%{citation_text}%",))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'citation': citation_text,
                    'verified': False,
                    'confidence': 0.7,
                    'source': 'original_mirsyma_db',
                    'fallback': True,
                    'details': dict(result) if result else {}
                }
            
            # Always return something for fallback reliability
            return {
                'citation': citation_text,
                'verified': False,
                'confidence': 0.5,
                'source': 'original_mirsyma_db',
                'fallback': True,
                'note': 'Fallback response - citation not found in database'
            }
            
        except Exception as e:
            logger.error(f"Original database error: {e}")
            # Ultra-reliable fallback
            return {
                'citation': citation_text,
                'verified': False,
                'confidence': 0.3,
                'source': 'original_mirsyma_db',
                'fallback': True,
                'error': str(e)
            }

    async def get_legal_concept_definition(self, concept_name: str) -> Optional[str]:
        """Basic concept lookup"""
        # Hardcoded fallback definitions for reliability
        basic_definitions = {
            "due process": "Constitutional guarantee of fair treatment",
            "equal protection": "Constitutional principle of equal treatment",
            "habeas corpus": "Legal protection against unlawful detention",
            "stare decisis": "Legal principle of following precedent"
        }
        
        return basic_definitions.get(concept_name.lower())
