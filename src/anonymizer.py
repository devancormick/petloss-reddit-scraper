"""Username anonymization for privacy protection."""
import hashlib
import uuid
from typing import Dict, Optional


class UsernameAnonymizer:
    """Handles username anonymization using secure hashing."""
    
    def __init__(self):
        """Initialize anonymizer with mapping dictionary."""
        self._username_to_id: Dict[str, str] = {}
        self._counter = 0
    
    def anonymize(self, username: Optional[str]) -> Optional[str]:
        """
        Anonymize a username by hashing and replacing with unique ID.
        
        Args:
            username: Original Reddit username (can be None for deleted users)
            
        Returns:
            Anonymized unique ID or None
        """
        if username is None or username in ('[deleted]', '[removed]'):
            return None
        
        # If already anonymized, return existing ID
        if username in self._username_to_id:
            return self._username_to_id[username]
        
        # Generate unique anonymized ID using SHA-256 hash
        # Using a combination of hash and counter for uniqueness
        hash_object = hashlib.sha256(username.encode('utf-8'))
        hash_hex = hash_object.hexdigest()[:8]
        unique_id = f"user_{hash_hex}_{self._counter:06d}"
        
        # Store mapping
        self._username_to_id[username] = unique_id
        self._counter += 1
        
        return unique_id
    
    def get_mapping(self) -> Dict[str, str]:
        """Get the username to anonymized ID mapping."""
        return self._username_to_id.copy()
    
    def get_stats(self) -> dict:
        """Get anonymization statistics."""
        return {
            'total_unique_users': len(self._username_to_id),
            'total_anonymizations': self._counter
        }
