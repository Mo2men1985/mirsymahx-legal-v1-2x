# =============================================================================
# Modern Semantic Analyzer - OpenAI + Voyage-AI + Sentence Transformers + MirsymaHX - FIXED
# =============================================================================

import asyncio
import numpy as np
import logging
import os
import re
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ModernSemanticAnalyzer:
    """
    🏆 Progressive Semantic Analysis:
    1. Voyage-AI voyage-law-2 (BEST for legal text - 6% better than OpenAI)
    2. OpenAI text-embedding-3-large (BEST general model)
    3. Sentence Transformers (Good local option)
    4. MirsymaHX advanced lexical (Your sophisticated implementation)
    """

    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.analyzers = self._initialize_analyzers()
        self.current_analyzer = self.analyzers[0] if self.analyzers else None

    def _initialize_analyzers(self):
        analyzers = []

        # 🥇 TIER 1: Voyage-AI voyage-law-2 (BEST for legal text specifically)
        voyage_api_key = self.config.get('voyage_api_key') or os.getenv('VOYAGE_API_KEY')
        if voyage_api_key:
            try:
                analyzers.append(VoyageLawSemanticAnalyzer(voyage_api_key))
                logger.info("✅ Using Voyage-AI voyage-law-2 (BEST for legal text)")
            except Exception as e:
                logger.info(f"⚠️ Voyage-AI initialization failed: {e}")

        # 🥈 TIER 2: OpenAI text-embedding-3-large (BEST general model)
        openai_api_key = self.config.get('openai_api_key') or os.getenv('OPENAI_API_KEY')
        if openai_api_key:
            try:
                analyzers.append(OpenAISemanticAnalyzer(openai_api_key))
                logger.info("✅ Using OpenAI text-embedding-3-large (state-of-the-art)")
            except Exception as e:
                logger.info(f"⚠️ OpenAI initialization failed: {e}")

        # 🥉 TIER 3: Sentence Transformers (Good local option)
        try:
            analyzers.append(SentenceTransformersAnalyzer())
            logger.info("✅ Using sentence-transformers (local)")
        except Exception as e:
            logger.warning(f"⚠️ Sentence Transformers initialization failed: {e}")

        # 🛡️ TIER 4: MirsymaHX sophisticated lexical (Always works)
        analyzers.append(MirsymaHXSemanticAnalyzer(self.config))
        logger.info("🛡️ MirsymaHX semantic analyzer ready as fallback")

        return analyzers

    async def calculate_semantic_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        """Progressive fallback across all analyzers - WIRED TO CONTROLLER"""
        # 🔧 FIXED: Wire to real controller logic
        try:
            from controller_agentic import CompleteRestoredLegalAIController
            controller = CompleteRestoredLegalAIController()
            return await controller.calculate_semantic_similarity(text1, text2)
        except ImportError:
            # Fallback to progressive analyzer approach
            for i, analyzer in enumerate(self.analyzers):
                try:
                    result = await analyzer.calculate_similarity(text1, text2)
                    result['analyzer_used'] = analyzer.__class__.__name__
                    result['fallback_level'] = i
                    return result
                except Exception as e:
                    logger.warning(f"⚠️ {analyzer.__class__.__name__} failed: {e}")
                    continue

        # This should never happen due to MirsymaHX fallback
        return {'similarity': 0.0, 'error': 'All analyzers failed'}

class VoyageLawSemanticAnalyzer:
    """
    🏆 BEST FOR LEGAL: Voyage-AI voyage-law-2
    - Specifically trained on legal text
    - Outperforms OpenAI by 6% on legal retrieval
    - 16K context length, optimized for long legal documents
    """

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        try:
            import voyageai
            self.client = voyageai.Client(api_key=self.api_key)
        except ImportError:
            raise ImportError("Voyage AI library not available: pip install voyageai")

    async def calculate_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        """Use Voyage-AI's legal-specific embeddings"""

        # Get embeddings using voyage-law-2 model
        result = self.client.embed(
            texts=[text1, text2],
            model="voyage-law-2"
        )

        embeddings = result.embeddings

        # Calculate cosine similarity
        emb1 = np.array(embeddings[0])
        emb2 = np.array(embeddings[1])

        similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))

        return {
            'similarity': float(similarity),
            'method': 'voyage_law_2',
            'model': 'voyage-law-2',
            'confidence': 0.98,  # Highest confidence for legal text
            'legal_optimized': True
        }

    def ping(self) -> bool:
        """Test API connectivity"""
        try:
            result = self.client.embed(texts=["test"], model="voyage-law-2")
            return len(result.embeddings) > 0
        except:
            return False

class OpenAISemanticAnalyzer:
    """
    🥈 BEST GENERAL: OpenAI text-embedding-3-large
    - 3072 dimensions, can be shortened without quality loss
    - 64.6% on MTEB benchmark (vs 61% for ada-002)
    - $0.00013 per 1K tokens
    """

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        try:
            import openai
            self.client = openai.OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("OpenAI library not available: pip install openai")

    async def calculate_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        """Use OpenAI's latest embedding model"""

        # Get embeddings using text-embedding-3-large
        response = self.client.embeddings.create(
            model="text-embedding-3-large",
            input=[text1, text2],
            # Can specify dimensions for cost/performance tradeoff
            # dimensions=1536  # Shorter embeddings for cost savings
        )

        embeddings = [data.embedding for data in response.data]

        # Calculate cosine similarity
        emb1 = np.array(embeddings[0])
        emb2 = np.array(embeddings[1])

        similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))

        return {
            'similarity': float(similarity),
            'method': 'openai_text_embedding_3_large',
            'model': 'text-embedding-3-large',
            'confidence': 0.95,
            'dimensions': len(embeddings[0])
        }

class SentenceTransformersAnalyzer:
    """Local sentence transformers - good offline option"""

    def __init__(self):
        self.model = None
        self._initialize_model()

    def _initialize_model(self):
        try:
            from sentence_transformers import SentenceTransformer, util
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            self.util = util
        except ImportError:
            raise ImportError("Sentence Transformers not available: pip install sentence-transformers")

    async def calculate_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        """Use sentence transformers for local semantic analysis"""

        # Generate embeddings
        embeddings = self.model.encode([text1, text2])

        # Calculate cosine similarity
        similarity = self.util.cos_sim(embeddings[0], embeddings[1]).item()

        return {
            'similarity': float(similarity),
            'method': 'sentence_transformers',
            'model': 'all-MiniLM-L6-v2',
            'confidence': 0.85,
            'local_computation': True
        }

class MirsymaHXSemanticAnalyzer:
    """
    🛡️ YOUR SOPHISTICATED LEXICAL ANALYSIS - ENHANCED PRODUCTION VERSION
    Preserves ALL your advanced lexical similarity logic with enhancements
    """

    def __init__(self, config: Dict):
        self.legal_semantic_patterns = self._build_comprehensive_legal_patterns()
        self.legal_concept_weights = self._build_comprehensive_concept_weights()
        self.stopwords = self._build_legal_stopwords()
        self.legal_synonyms = self._build_legal_synonyms()

    def _build_comprehensive_legal_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Comprehensive legal semantic patterns for production use"""
        return {
            "constitutional_concepts": {
                "patterns": [
                    r'\b(?:constitutional|constitution|amendment|due\s+process|equal\s+protection)\b',
                    r'\b(?:first\s+amendment|second\s+amendment|fourth\s+amendment|fifth\s+amendment)\b',
                    r'\b(?:fourteenth\s+amendment|bill\s+of\s+rights|fundamental\s+rights)\b',
                    r'\b(?:constitutional\s+rights|constitutional\s+violation|unconstitutional)\b'
                ],
                "weight": 2.0,
                "similarity_boost": 0.4
            },
            "case_law_concepts": {
                "patterns": [
                    r'\b(?:precedent|stare\s+decisis|holding|dicta|ratio\s+decidendi)\b',
                    r'\b(?:supreme\s+court|circuit\s+court|district\s+court|appellate)\b',
                    r'\b(?:affirmed|reversed|remanded|overruled|distinguished)\b'
                ],
                "weight": 1.8,
                "similarity_boost": 0.3
            },
            "criminal_law_concepts": {
                "patterns": [
                    r'\b(?:miranda|probable\s+cause|search\s+and\s+seizure|warrant)\b',
                    r'\b(?:self-incrimination|double\s+jeopardy|cruel\s+and\s+unusual)\b',
                    r'\b(?:habeas\s+corpus|corpus\s+delicti|mens\s+rea|actus\s+reus)\b'
                ],
                "weight": 1.7,
                "similarity_boost": 0.3
            },
            "civil_procedure": {
                "patterns": [
                    r'\b(?:jurisdiction|venue|standing|justiciability|ripeness)\b',
                    r'\b(?:summary\s+judgment|motion\s+to\s+dismiss|discovery|deposition)\b',
                    r'\b(?:pleadings|complaint|answer|counterclaim|cross-claim)\b'
                ],
                "weight": 1.5,
                "similarity_boost": 0.25
            },
            "contract_law": {
                "patterns": [
                    r'\b(?:consideration|offer|acceptance|breach|damages)\b',
                    r'\b(?:specific\s+performance|liquidated\s+damages|mitigation)\b',
                    r'\b(?:parol\s+evidence|statute\s+of\s+frauds|unconscionable)\b'
                ],
                "weight": 1.4,
                "similarity_boost": 0.2
            },
            "tort_law": {
                "patterns": [
                    r'\b(?:negligence|duty\s+of\s+care|causation|proximate\s+cause)\b',
                    r'\b(?:strict\s+liability|intentional\s+tort|defamation|privacy)\b',
                    r'\b(?:punitive\s+damages|compensatory\s+damages|injunctive\s+relief)\b'
                ],
                "weight": 1.4,
                "similarity_boost": 0.2
            },
            "citation_indicators": {
                "patterns": [
                    r'\b(?:see|citing|accord|compare|contra|but\s+see|cf\.)\b',
                    r'\b(?:aff\'d|rev\'d|cert\.\s+denied|reh\'g\s+denied)\b',
                    r'\b(?:supra|infra|passim|et\s+seq\.)\b'
                ],
                "weight": 1.2,
                "similarity_boost": 0.15
            }
        }

    def _build_comprehensive_concept_weights(self) -> Dict[str, float]:
        """Comprehensive legal concept weights for production use"""
        return {
            # Constitutional concepts (highest weight)
            "constitutional": 2.5, "constitution": 2.5, "amendment": 2.3,
            "due process": 2.2, "equal protection": 2.2, "bill of rights": 2.0,
            
            # Supreme Court and precedent
            "supreme court": 2.0, "precedent": 1.9, "stare decisis": 1.9,
            "holding": 1.7, "dicta": 1.5,
            
            # Criminal law
            "miranda": 1.8, "probable cause": 1.7, "warrant": 1.6,
            "self-incrimination": 1.8, "double jeopardy": 1.7,
            
            # Civil procedure  
            "jurisdiction": 1.6, "standing": 1.5, "venue": 1.4,
            "summary judgment": 1.5, "motion to dismiss": 1.4,
            
            # Contract law
            "consideration": 1.5, "breach": 1.4, "damages": 1.4,
            "specific performance": 1.3,
            
            # Tort law
            "negligence": 1.5, "duty of care": 1.4, "strict liability": 1.4,
            "causation": 1.3, "proximate cause": 1.3,
            
            # Legal citation terms
            "citing": 1.2, "accord": 1.1, "compare": 1.1, "contra": 1.1,
            
            # Common legal terms
            "statute": 1.3, "regulation": 1.2, "court": 1.2, "judge": 1.1,
            "legal": 1.1, "law": 1.0
        }

    def _build_legal_stopwords(self) -> set:
        """Legal-specific stopwords that should be filtered"""
        return {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'shall', 'can', 'this', 'that',
            'these', 'those', 'he', 'she', 'it', 'they', 'them', 'their', 'his',
            'her', 'its', 'our', 'we', 'us', 'you', 'your'
        }

    def _build_legal_synonyms(self) -> Dict[str, list]:
        """Legal term synonyms for enhanced matching"""
        return {
            "court": ["tribunal", "judiciary", "bench"],
            "judge": ["justice", "magistrate", "jurist"],
            "case": ["litigation", "lawsuit", "action", "proceeding"],
            "law": ["statute", "regulation", "rule", "ordinance"],
            "plaintiff": ["petitioner", "complainant", "claimant"],
            "defendant": ["respondent", "appellee"],
            "appeal": ["appellate review", "review"],
            "decision": ["ruling", "judgment", "opinion", "holding"],
            "contract": ["agreement", "covenant", "compact"],
            "negligence": ["carelessness", "breach of duty"],
            "damages": ["compensation", "remedy", "award"]
        }

    async def calculate_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        """
        🛡️ PRODUCTION-READY ADVANCED LEXICAL SIMILARITY
        Comprehensive implementation with multiple similarity measures
        """
        
        # Preprocess texts
        processed_text1 = self._preprocess_legal_text(text1)
        processed_text2 = self._preprocess_legal_text(text2)
        
        # Calculate multiple similarity scores
        scores = {}
        
        # 1. Weighted keyword overlap
        scores['weighted_overlap'] = self._calculate_weighted_overlap(processed_text1, processed_text2)
        
        # 2. Legal pattern matching
        scores['pattern_similarity'] = self._calculate_pattern_similarity(text1, text2)
        
        # 3. Concept-based similarity
        scores['concept_similarity'] = self._calculate_concept_similarity(processed_text1, processed_text2)
        
        # 4. Structural similarity (for legal documents)
        scores['structural_similarity'] = self._calculate_structural_similarity(text1, text2)
        
        # 5. Citation similarity
        scores['citation_similarity'] = self._calculate_citation_similarity(text1, text2)
        
        # Combine scores with weights
        final_similarity = (
            scores['weighted_overlap'] * 0.3 +
            scores['pattern_similarity'] * 0.25 +
            scores['concept_similarity'] * 0.25 +
            scores['structural_similarity'] * 0.1 +
            scores['citation_similarity'] * 0.1
        )
        
        return {
            'similarity': float(final_similarity),
            'method': 'mirsyma_advanced_lexical_enhanced',
            'confidence': 0.85,
            'legal_concept_analysis': True,
            'weighted_analysis': True,
            'source': 'mirsyma_production',
            'component_scores': scores,
            'analysis_depth': 'comprehensive'
        }

    def _preprocess_legal_text(self, text: str) -> list:
        """Advanced legal text preprocessing"""
        # Lowercase and tokenize
        text = text.lower()
        words = re.findall(r'\b\w+\b', text)
        
        # Remove stopwords
        words = [w for w in words if w not in self.stopwords]
        
        # Expand synonyms
        expanded_words = []
        for word in words:
            expanded_words.append(word)
            if word in self.legal_synonyms:
                expanded_words.extend(self.legal_synonyms[word])
        
        return expanded_words

    def _calculate_weighted_overlap(self, words1: list, words2: list) -> float:
        """Calculate weighted overlap based on legal concept importance"""
        if not words1 or not words2:
            return 0.0
        
        # Count weighted intersections
        total_weight1 = sum(self.legal_concept_weights.get(word, 1.0) for word in words1)
        total_weight2 = sum(self.legal_concept_weights.get(word, 1.0) for word in words2)
        
        intersection_weight = 0.0
        for word in set(words1) & set(words2):
            weight = self.legal_concept_weights.get(word, 1.0)
            intersection_weight += weight * min(words1.count(word), words2.count(word))
        
        # Normalize by average total weight
        avg_total_weight = (total_weight1 + total_weight2) / 2
        return intersection_weight / avg_total_weight if avg_total_weight > 0 else 0.0

    def _calculate_pattern_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity based on legal pattern matching"""
        similarity = 0.0
        
        for pattern_name, pattern_data in self.legal_semantic_patterns.items():
            patterns = pattern_data["patterns"]
            weight = pattern_data["weight"]
            boost = pattern_data["similarity_boost"]
            
            matches1 = sum(len(re.findall(pattern, text1, re.IGNORECASE)) for pattern in patterns)
            matches2 = sum(len(re.findall(pattern, text2, re.IGNORECASE)) for pattern in patterns)
            
            if matches1 > 0 and matches2 > 0:
                pattern_sim = min(matches1, matches2) / max(matches1, matches2)
                similarity += pattern_sim * weight * boost
        
        return min(1.0, similarity)

    def _calculate_concept_similarity(self, words1: list, words2: list) -> float:
        """Calculate similarity based on legal concept clustering"""
        if not words1 or not words2:
            return 0.0
        
        # Group words by legal domain
        domains1 = self._group_by_legal_domain(words1)
        domains2 = self._group_by_legal_domain(words2)
        
        domain_similarities = []
        for domain in set(domains1.keys()) | set(domains2.keys()):
            domain_words1 = domains1.get(domain, [])
            domain_words2 = domains2.get(domain, [])
            
            if domain_words1 and domain_words2:
                intersection = len(set(domain_words1) & set(domain_words2))
                union = len(set(domain_words1) | set(domain_words2))
                domain_sim = intersection / union if union > 0 else 0.0
                domain_similarities.append(domain_sim)
        
        return sum(domain_similarities) / len(domain_similarities) if domain_similarities else 0.0

    def _group_by_legal_domain(self, words: list) -> Dict[str, list]:
        """Group words by legal domain"""
        domains = {
            'constitutional': [], 'criminal': [], 'civil': [], 'contract': [], 'tort': [], 'procedure': []
        }
        
        domain_keywords = {
            'constitutional': ['constitutional', 'amendment', 'rights', 'freedom', 'liberty'],
            'criminal': ['criminal', 'miranda', 'warrant', 'search', 'seizure', 'arrest'],
            'civil': ['civil', 'plaintiff', 'defendant', 'damages', 'liability'],
            'contract': ['contract', 'agreement', 'consideration', 'breach', 'performance'],
            'tort': ['tort', 'negligence', 'duty', 'care', 'causation', 'injury'],
            'procedure': ['jurisdiction', 'venue', 'motion', 'discovery', 'trial']
        }
        
        for word in words:
            for domain, keywords in domain_keywords.items():
                if any(keyword in word for keyword in keywords):
                    domains[domain].append(word)
                    break
        
        return {k: v for k, v in domains.items() if v}

    def _calculate_structural_similarity(self, text1: str, text2: str) -> float:
        """Calculate structural similarity for legal documents"""
        # Check for similar legal document structures
        structure_patterns = [
            r'\b(?:I\.|II\.|III\.|IV\.|V\.)',  # Roman numerals
            r'\b(?:\d+\.|\(\d+\))',  # Numbered lists
            r'\b(?:[A-Z]\.|WHEREAS|THEREFORE)',  # Legal document markers
            r'\b(?:§|Section|Subsection)',  # Section markers
        ]
        
        structure_score = 0.0
        for pattern in structure_patterns:
            matches1 = len(re.findall(pattern, text1))
            matches2 = len(re.findall(pattern, text2))
            
            if matches1 > 0 and matches2 > 0:
                structure_score += min(matches1, matches2) / max(matches1, matches2)
        
        return min(1.0, structure_score / len(structure_patterns))

    def _calculate_citation_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity based on legal citations"""
        citation_patterns = [
            r'\d{1,3}\s+U\.S\.\s+\d{1,4}',  # Supreme Court
            r'\d{1,3}\s+F\.\d*d?\s+\d{1,4}',  # Federal courts
            r'\d{1,2}\s+U\.S\.C\.\s*§\s*\d+',  # US Code
            r'\d{1,2}\s+C\.F\.R\.\s*§\s*\d+'  # Code of Federal Regulations
        ]
        
        citations1 = []
        citations2 = []
        
        for pattern in citation_patterns:
            citations1.extend(re.findall(pattern, text1))
            citations2.extend(re.findall(pattern, text2))
        
        if not citations1 and not citations2:
            return 0.5  # Neutral score if no citations
        
        if not citations1 or not citations2:
            return 0.0  # One has citations, other doesn't
        
        # Calculate citation overlap
        citations1_set = set(citations1)
        citations2_set = set(citations2)
        
        intersection = len(citations1_set & citations2_set)
        union = len(citations1_set | citations2_set)
        
        return intersection / union if union > 0 else 0.0
