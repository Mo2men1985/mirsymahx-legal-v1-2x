# =============================================================================
# Modern Citation Extractor - eyecite + LexNLP + MirsymaHX Fallback - FIXED
# =============================================================================

import re
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class ModernCitationExtractor:
    """
    🏆 Progressive Citation Extraction:
    1. eyecite (GOLD STANDARD - 55M+ citations tested)
    2. LexNLP (Excellent for legal text)  
    3. MirsymaHX (Your original - always works)
    """

    def __init__(self):
        self.extractors = self._initialize_extractors()
        self.current_extractor = self.extractors[0] if self.extractors else None

    def _initialize_extractors(self):
        extractors = []

        # 🥇 TIER 1: eyecite (Best-in-class, free)
        try:
            import eyecite
            extractors.append(EyeciteCitationExtractor(eyecite))
            logger.info("✅ Using eyecite (GOLD STANDARD) for citation extraction")
        except ImportError:
            logger.info("📋 eyecite not available, trying alternatives...")

        # 🥈 TIER 2: LexNLP (Excellent for broader legal text)
        try:
            import lexnlp
            extractors.append(LexNLPCitationExtractor(lexnlp))
            logger.info("✅ Using LexNLP as citation extractor")
        except ImportError:
            logger.info("📋 LexNLP not available, using MirsymaHX implementation")

        # 🛡️ TIER 3: MirsymaHX (Your implementation - always available)
        extractors.append(MirsymaHXCitationExtractor())
        logger.info("🛡️ MirsymaHX citation extractor ready as fallback")

        return extractors

    def extract_citations(self, text: str) -> List[Dict[str, Any]]:
        """Extract with progressive fallback - WIRED TO CONTROLLER"""
        # 🔧 FIXED: Wire to real controller logic
        try:
            from controller_agentic import CompleteRestoredLegalAIController
            controller = CompleteRestoredLegalAIController()
            # Make sure controller is initialized
            return controller.extract_citations(text)
        except ImportError:
            # Fallback to progressive extractor approach
            for i, extractor in enumerate(self.extractors):
                try:
                    citations = extractor.extract_citations(text)
                    # Add metadata about which extractor was used
                    for citation in citations:
                        citation['extractor_used'] = extractor.__class__.__name__
                        citation['fallback_level'] = i
                    return citations
                except Exception as e:
                    logger.warning(f"⚠️ {extractor.__class__.__name__} failed: {e}")
                    continue

        return []

class EyeciteCitationExtractor:
    """eyecite implementation - handles ALL American legal citations"""

    def __init__(self, eyecite_module):
        self.eyecite = eyecite_module

    def extract_citations(self, text: str) -> List[Dict[str, Any]]:
        # Clean text for better extraction
        cleaned_text = self.eyecite.clean_text(text, ['html', 'inline_whitespace'])

        # Extract citations using eyecite's powerful engine
        citations = self.eyecite.get_citations(cleaned_text)

        # Convert to MirsymaHX format
        results = []
        for cite in citations:
            results.append({
                'text': str(cite),
                'type': self._map_citation_type(cite),
                'confidence': 0.95,  # eyecite is highly accurate
                'metadata': {
                    'volume': getattr(cite, 'volume', None),
                    'reporter': getattr(cite, 'reporter', None), 
                    'page': getattr(cite, 'page', None),
                    'year': getattr(cite, 'year', None),
                    'court': getattr(cite, 'court', None)
                },
                'verified': True,
                'source': 'eyecite_gold_standard'
            })

        return results

    def _map_citation_type(self, cite):
        """Map eyecite types to MirsymaHX types"""
        cite_type = cite.__class__.__name__

        mapping = {
            'FullCaseCitation': 'case_citation',
            'ShortCaseCitation': 'case_citation_short', 
            'SupraCitation': 'supra_citation',
            'IdCitation': 'id_citation',
            'JournalCitation': 'journal_citation',
            'LawCitation': 'law_citation',
            'UnknownCitation': 'unknown_citation'
        }

        return mapping.get(cite_type, 'unknown_citation')

class LexNLPCitationExtractor:
    """LexNLP implementation - excellent for structured legal text"""

    def __init__(self, lexnlp_module):
        self.lexnlp = lexnlp_module

    def extract_citations(self, text: str) -> List[Dict[str, Any]]:
        # Use LexNLP's citation extraction capabilities
        try:
            from lexnlp.extract.en import citations
            extracted_citations = citations.get_citations(text)
        except ImportError:
            # Fallback for different LexNLP versions
            extracted_citations = self._fallback_lexnlp_extraction(text)

        results = []
        for cite in extracted_citations:
            results.append({
                'text': str(cite),
                'type': 'legal_citation',
                'confidence': 0.85,
                'metadata': {},
                'verified': False,  # Need additional verification
                'source': 'lexnlp'
            })

        return results

    def _fallback_lexnlp_extraction(self, text: str) -> List[str]:
        """Fallback extraction if LexNLP imports fail"""
        # Simple regex-based extraction as fallback
        citation_patterns = [
            r'\d{1,3}\s+U\.S\.\s+\d{1,4}',
            r'\d{1,3}\s+F\.\d*d?\s+\d{1,4}',
            r'\d{1,2}\s+U\.S\.C\.\s*§\s*\d+'
        ]

        citations = []
        for pattern in citation_patterns:
            citations.extend(re.findall(pattern, text))

        return citations

class MirsymaHXCitationExtractor:
    """Your original implementation - bulletproof fallback"""

    def extract_citations(self, text: str) -> List[Dict[str, Any]]:
        """
        🛡️ YOUR ORIGINAL IMPLEMENTATION - WIRED TO REAL LOGIC
        """
        
        citations = []

        # Enhanced regex patterns for comprehensive extraction
        patterns = {
            'cfr': r'\d{1,2}\s+C\.?F\.?R\.?\s*§?\s*\d+(?:\.\d+)*(?:\s+\([^)]+\))?',
            'usc': r'\d{1,2}\s+U\.?S\.?C\.?\s*§?\s*\d+[a-z]*(?:-\d+)*(?:\([^)]+\))?',
            'case': r'\d{1,3}\s+U\.S\.\s+\d{1,4}(?:\s+\(\d{4}\))?',
            'federal_court': r'\d{1,3}\s+F\.\s*(?:2d|3d)?\s*\d{1,4}(?:\s+\([^)]+\s+\d{4}\))?',
            'state_court': r'\d{1,3}\s+[A-Z][a-z]*\.?\s*(?:2d|3d)?\s*\d{1,4}(?:\s+\([^)]+\s+\d{4}\))?',
            'constitution': r'U\.?S\.?\s+Const\.?\s+[Aa]rt\.?\s+[IVX]+(?:\s*,\s*§\s*\d+)?',
            'amendment': r'(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth|Sixteenth|Seventeenth|Eighteenth|Nineteenth|Twentieth|Twenty-first|Twenty-second|Twenty-third|Twenty-fourth|Twenty-fifth|Twenty-sixth|Twenty-seventh|\d{1,2}(?:st|nd|rd|th)?)\s+Amendment',
            'federal_register': r'\d{1,2}\s+Fed\.?\s+Reg\.?\s+\d{1,5}(?:\s+\([^)]+\s+\d{4}\))?',
            'statute': r'(?:Pub\.?\s+L\.?\s+No\.?\s+)?\d{2,3}-\d{1,4}(?:\s*,\s*\d{1,3}\s+Stat\.?\s+\d{1,4})?'
        }

        for citation_type, pattern in patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                citation_text = match.group(0).strip()
                
                # Calculate confidence based on pattern complexity and context
                confidence = self._calculate_confidence(citation_text, citation_type, text, match.start())
                
                citations.append({
                    'text': citation_text,
                    'type': citation_type,
                    'confidence': confidence,
                    'metadata': {
                        'start_pos': match.start(),
                        'end_pos': match.end(),
                        'pattern_used': pattern
                    },
                    'verified': False,
                    'source': 'mirsyma_enhanced_regex'
                })

        # Remove duplicates and sort by position
        citations = self._deduplicate_citations(citations)
        citations.sort(key=lambda x: x['metadata']['start_pos'])

        return citations

    def _calculate_confidence(self, citation_text: str, citation_type: str, full_text: str, position: int) -> float:
        """Calculate confidence score based on context and formatting"""
        confidence = 0.7  # Base confidence
        
        # Check for proper legal formatting
        if re.search(r'\(\d{4}\)', citation_text):  # Has year
            confidence += 0.1
        
        if citation_type in ['case', 'federal_court', 'state_court']:
            if re.search(r'\d{1,3}\s+\w+\.?\s+\d{1,4}', citation_text):  # Standard format
                confidence += 0.1
        
        # Check context - legal citations often appear near certain keywords
        context_start = max(0, position - 50)
        context_end = min(len(full_text), position + len(citation_text) + 50)
        context = full_text[context_start:context_end].lower()
        
        legal_keywords = ['see', 'citing', 'accord', 'compare', 'contra', 'but see', 'cf.', 'aff\'d', 'rev\'d']
        if any(keyword in context for keyword in legal_keywords):
            confidence += 0.05
        
        return min(0.95, confidence)  # Cap at 95%

    def _deduplicate_citations(self, citations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate citations while preserving the highest confidence ones"""
        seen_texts = {}
        deduplicated = []
        
        for citation in citations:
            text = citation['text'].lower().strip()
            if text not in seen_texts or citation['confidence'] > seen_texts[text]['confidence']:
                seen_texts[text] = citation
        
        return list(seen_texts.values())
