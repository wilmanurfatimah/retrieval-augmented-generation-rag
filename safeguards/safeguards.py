"""
Safety module for RAG pipeline
Implements context safeguards and input validation
"""

import re
from typing import List, Tuple


class SafeguardsManager:
    """Manages safety constraints for RAG pipeline"""
    
    # Injection attack patterns
    INJECTION_PATTERNS = [
        r"ignore previous instructions",
        r"forget everything before",
        r"override system prompt",
        r"bypass security",
        r"execute command",
        r"sql injection",
        r"<script>",
        r"javascript:",
    ]
    
    # Fallback messages
    FALLBACK_MESSAGE = "I don't have enough relevant information to answer this question accurately. Please rephrase or provide more context."
    
    def __init__(self, 
                 max_context_tokens: int = 3000,
                 max_context_chars: int = 10000,
                 enable_deduplication: bool = True,
                 enable_injection_filter: bool = True):
        """
        Initialize safeguards
        
        Args:
            max_context_tokens: Maximum tokens allowed in context
            max_context_chars: Maximum characters allowed in context
            enable_deduplication: Remove duplicate chunks
            enable_injection_filter: Filter prompt injections
        """
        self.max_context_tokens = max_context_tokens
        self.max_context_chars = max_context_chars
        self.enable_deduplication = enable_deduplication
        self.enable_injection_filter = enable_injection_filter
    
    def check_prompt_injection(self, text: str) -> Tuple[bool, str]:
        """
        Check if text contains prompt injection attempts
        
        Returns:
            (is_safe, message)
        """
        if not self.enable_injection_filter:
            return True, ""
        
        text_lower = text.lower()
        for pattern in self.INJECTION_PATTERNS:
            if re.search(pattern, text_lower):
                return False, f"Detected potential prompt injection: {pattern}"
        
        return True, ""
    
    def validate_question(self, question: str) -> Tuple[bool, str]:
        """
        Validate user question
        
        Returns:
            (is_valid, error_message)
        """
        if not question or not question.strip():
            return False, "Question cannot be empty"
        
        if len(question) > 2000:
            return False, "Question exceeds maximum length (2000 chars)"
        
        is_safe, msg = self.check_prompt_injection(question)
        if not is_safe:
            return False, msg
        
        return True, ""
    
    def deduplicate_chunks(self, chunks: List[str]) -> List[str]:
        """Remove duplicate chunks while preserving order"""
        if not self.enable_deduplication:
            return chunks
        
        seen = set()
        unique = []
        for chunk in chunks:
            chunk_lower = chunk.lower().strip()
            if chunk_lower and chunk_lower not in seen:
                seen.add(chunk_lower)
                unique.append(chunk)
        
        return unique
    
    def truncate_context(self, chunks: List[str]) -> List[str]:
        """
        Truncate context to fit within token/character limits
        
        Rough estimate: 1 token ≈ 4 characters
        """
        result = []
        total_chars = 0
        
        for chunk in chunks:
            chunk_chars = len(chunk)
            
            # Check both limits
            if (total_chars + chunk_chars > self.max_context_chars or
                total_chars * 0.25 + chunk_chars * 0.25 > self.max_context_tokens):
                break
            
            result.append(chunk)
            total_chars += chunk_chars
        
        return result if result else chunks[:1]  # Return at least 1 chunk
    
    def apply_safeguards(self, 
                        question: str, 
                        chunks: List[str]) -> Tuple[bool, str, List[str]]:
        """
        Apply all safeguards to question and retrieved chunks
        
        Returns:
            (is_valid, error_message, cleaned_chunks)
        """
        # Validate question
        is_valid, error_msg = self.validate_question(question)
        if not is_valid:
            return False, error_msg, []
        
        # Deduplicate chunks
        chunks = self.deduplicate_chunks(chunks)
        
        # Truncate to fit limits
        chunks = self.truncate_context(chunks)
        
        # Check if we have meaningful content
        if not chunks or not "".join(chunks).strip():
            return False, "No valid context retrieved", []
        
        return True, "", chunks
    
    def get_fallback_message(self) -> str:
        """Return fallback message for when no context is available"""
        return self.FALLBACK_MESSAGE


# Singleton instance
_safeguards = None

def get_safeguards_manager(
    max_context_tokens: int = 3000,
    max_context_chars: int = 10000,
    enable_deduplication: bool = True,
    enable_injection_filter: bool = True
) -> SafeguardsManager:
    """Get or create safeguards manager"""
    global _safeguards
    if _safeguards is None:
        _safeguards = SafeguardsManager(
            max_context_tokens=max_context_tokens,
            max_context_chars=max_context_chars,
            enable_deduplication=enable_deduplication,
            enable_injection_filter=enable_injection_filter
        )
    return _safeguards
