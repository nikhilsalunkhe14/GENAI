"""
Advanced PII (Personally Identifiable Information) masking service.
Uses regex patterns + NLP-based entity recognition.
"""
import re
import logging
from typing import List, Tuple
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class PIIMasker(ABC):
    """Abstract PII masker interface."""
    
    @abstractmethod
    def mask(self, text: str) -> str:
        """Mask PII in text."""
        pass


class RegexPIIMasker(PIIMasker):
    """Regex-based PII masking."""
    
    # Regex patterns for common PII
    PATTERNS = {
        "EMAIL": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "PHONE": r'\b(?:\+?1[-.]?)?(?:\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4})\b',
        "SSN": r'\b\d{3}-\d{2}-\d{4}\b',
        "CREDIT_CARD": r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
        "ZIP": r'\b\d{5}(?:-\d{4})?\b',
        "IPV4": r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b',
    }
    
    def mask(self, text: str) -> str:
        """Apply regex-based PII masking."""
        masked_text = text
        for pii_type, pattern in self.PATTERNS.items():
            replacement = f"[{pii_type}_MASKED]"
            masked_text = re.sub(pattern, replacement, masked_text, flags=re.IGNORECASE)
        return masked_text


class NLPPIIMasker(PIIMasker):
    """NLP-based PII masking using Presidio (lightweight)."""
    
    def __init__(self):
        """Initialize Presidio analyzer."""
        try:
            from presidio_analyzer import AnalyzerEngine
            self.analyzer = AnalyzerEngine()
            self.available = True
            logger.info("✓ Presidio NLP analyzer loaded")
        except ImportError:
            logger.warning("⚠ Presidio not available, falling back to regex")
            self.available = False
            self.analyzer = None
    
    def mask(self, text: str) -> str:
        """Apply NLP-based PII masking using Presidio."""
        if not self.available or not self.analyzer:
            return text
        
        try:
            results = self.analyzer.analyze(text=text, language="en")
            offset = 0
            masked_text = text
            
            # Sort results by start position (ascending)
            for result in sorted(results, key=lambda r: r.start):
                entity_type = result.entity_type
                start = result.start + offset
                end = result.end + offset
                replacement = f"[{entity_type}_MASKED]"
                
                masked_text = masked_text[:start] + replacement + masked_text[end:]
                offset += len(replacement) - (result.end - result.start)
            
            return masked_text
        except Exception as e:
            logger.error(f"NLP masking error: {str(e)}")
            return text


class CompositePIIMasker(PIIMasker):
    """Composite masker using both regex and NLP."""
    
    def __init__(self):
        """Initialize both maskers."""
        self.regex_masker = RegexPIIMasker()
        self.nlp_masker = NLPPIIMasker()
    
    def mask(self, text: str) -> str:
        """Apply both regex and NLP masking (layered approach)."""
        # First pass: regex patterns (fast)
        masked = self.regex_masker.mask(text)
        # Second pass: NLP-based entity recognition (comprehensive)
        masked = self.nlp_masker.mask(masked)
        return masked


class PIIMaskingService:
    """PII masking service facade."""
    
    def __init__(self):
        """Initialize with composite masker."""
        self.masker = CompositePIIMasker()
        logger.info("✓ PII Masking Service initialized")
    
    def mask_text(self, text: str) -> str:
        """
        Mask PII in text using layered approach.
        
        Args:
            text: Input text to mask
            
        Returns:
            Masked text with PII replaced
        """
        if not text or not isinstance(text, str):
            return text
        
        try:
            return self.masker.mask(text)
        except Exception as e:
            logger.error(f"PII masking failed: {str(e)}")
            # Fail safely - return original if masking fails
            return text
    
    def get_masking_report(self, original: str, masked: str) -> dict:
        """Get report of masked entities."""
        return {
            "original_length": len(original),
            "masked_length": len(masked),
            "entities_masked": len(re.findall(r'\[.*?_MASKED\]', masked)),
        }


# Lazy global service accessor
_pii_service_instance: PIIMaskingService | None = None

def get_pii_service() -> PIIMaskingService:
    """Return a singleton PII masking service, creating it on first access.

    This avoids importing heavyweight optional dependencies (like Presidio)
    during initial module import time. The constructor will only run when the
    service is actually used.
    """
    global _pii_service_instance
    if _pii_service_instance is None:
        _pii_service_instance = PIIMaskingService()
    return _pii_service_instance