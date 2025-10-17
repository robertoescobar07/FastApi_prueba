import re
from typing import Dict, Any

class MessageProcessor:
    def __init__(self):
        self.inappropriate_words = {
            'malapalabra', 'insulto', 'groseria', 'ofensivo', 'palabrota'
        }
    
    def process_message(self, message_data: Dict[str, Any]) -> Dict[str, Any]:
        content = message_data['content']
        
        processed_content = self._filter_inappropriate_content(content)
        message_length = len(content)
        word_count = len(content.split())
        
        return {
            'processed_content': processed_content,
            'message_length': message_length,
            'word_count': word_count
        }
    
    def _filter_inappropriate_content(self, content: str) -> str:
        words = content.split()
        filtered_words = []
        
        for word in words:
            clean_word = re.sub(r'[^\w\s]', '', word.lower())
            
            if clean_word in self.inappropriate_words:
                filtered_words.append('***')
            else:
                filtered_words.append(word)
        
        return ' '.join(filtered_words)

message_processor = MessageProcessor()