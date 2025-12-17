import google.generativeai as genai
from odoo.exceptions import UserError
import time
import logging

_logger = logging.getLogger(__name__)


class GeminiService:
    """Service pour gérer les appels à l'API Gemini"""
    
    def __init__(self, chatbot_record):
        """Initialiser le service avec la configuration du chatbot"""
        self.chatbot = chatbot_record
        self.api_key = chatbot_record.api_key
        self.model_name = chatbot_record.model_name
        self.system_prompt = chatbot_record.system_prompt
        self.temperature = chatbot_record.temperature
        self.max_tokens = chatbot_record.max_tokens
        
        if not self.api_key:
            raise UserError("Clé API Gemini non configurée")
        
        try:
            genai.configure(api_key=self.api_key)
        except Exception as e:
            raise UserError(f"Erreur de configuration Gemini: {str(e)}")
    
    def send_message(self, message_content, conversation_history=None):
        """
        Envoyer un message à Gemini et obtenir une réponse
        
        Args:
            message_content: Le message utilisateur
            conversation_history: Historique des messages [{'role': 'user|assistant', 'content': '...'}]
        
        Returns:
            dict avec 'response', 'tokens_used', 'response_time'
        """
        try:
            start_time = time.time()
            
            # Construire l'historique pour Gemini
            chat_history = []
            if conversation_history:
                for msg in conversation_history:
                    chat_history.append({
                        'role': msg['role'],
                        'parts': [{'text': msg['content']}]
                    })
            
            # Créer le modèle
            model = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=self.system_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=self.max_tokens,
                )
            )
            
            # Créer une session de chat
            chat = model.start_chat(history=chat_history)
            
            # Envoyer le message
            response = chat.send_message(message_content)
            
            response_time = time.time() - start_time
            
            return {
                'success': True,
                'response': response.text,
                'tokens_used': 0,  # Gemini ne fournit pas le compte exact en free tier
                'response_time': response_time
            }
        
        except Exception as e:
            _logger.error(f"Erreur Gemini: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'response': None
            }
    
    def test_connection(self):
        """Tester la connexion API"""
        try:
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content("Dis 'Test réussi'")
            return {'success': True, 'message': response.text}
        except Exception as e:
            return {'success': False, 'message': str(e)}
