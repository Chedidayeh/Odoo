import json
from odoo import http
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)


class GeminiChatbotController(http.Controller):
    """Contrôleur pour l'API Gemini"""
    
    @http.route('/gemini/send_message', type='json', auth='user', methods=['POST'])
    def send_message(self, **kwargs):
        """
        Endpoint pour envoyer un message au chatbot Gemini
        
        POST /gemini/send_message
        {
            'message': 'Votre message',
            'conversation_id': 123  # optionnel
        }
        """
        try:
            data = request.jsonrequest
            message = data.get('message')
            conversation_id = data.get('conversation_id')
            
            if not message:
                return {'success': False, 'error': 'Message vide'}
            
            # Récupérer ou créer une conversation
            if conversation_id:
                conversation = request.env['gemini.conversation'].browse(conversation_id)
                if not conversation.exists():
                    return {'success': False, 'error': 'Conversation non trouvée'}
            else:
                # Créer une nouvelle conversation
                chatbot = request.env['gemini.chatbot'].search([], limit=1)
                if not chatbot:
                    return {'success': False, 'error': 'Aucun chatbot configuré'}
                
                conversation = request.env['gemini.conversation'].create({
                    'chatbot_id': chatbot.id,
                    'user_id': request.env.user.id,
                })
            
            # Importer le service
            from ..services.gemini_service import GeminiService
            
            # Obtenir le chatbot
            chatbot = conversation.chatbot_id
            
            # Créer le service
            gemini_service = GeminiService(chatbot)
            
            # Obtenir l'historique
            history = conversation.get_conversation_history()
            
            # Envoyer le message
            result = gemini_service.send_message(message, history)
            
            if result['success']:
                # Sauvegarder les messages
                request.env['gemini.message'].create_message(
                    conversation.id,
                    'user',
                    message,
                    tokens=0,
                    response_time=0
                )
                
                request.env['gemini.message'].create_message(
                    conversation.id,
                    'assistant',
                    result['response'],
                    tokens=result.get('tokens_used', 0),
                    response_time=result.get('response_time', 0)
                )
                
                # Mettre à jour la date de dernière mise à jour
                conversation.updated_date = request.env['ir.fields.converter'].parse_datetime(
                    request.env,
                    request.env['ir.config_parameter'].sudo().get_param('system.time_now') or 
                    request.env['ir.fields'].datetime_now()
                )
                
                return {
                    'success': True,
                    'conversation_id': conversation.id,
                    'message': result['response'],
                    'response_time': result.get('response_time'),
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Erreur inconnue'),
                    'conversation_id': conversation.id,
                }
        
        except Exception as e:
            _logger.exception(f"Erreur dans send_message: {str(e)}")
            return {
                'success': False,
                'error': f'Erreur serveur: {str(e)}'
            }
    
    @http.route('/gemini/get_conversation/<int:conversation_id>', type='json', auth='user')
    def get_conversation(self, conversation_id, **kwargs):
        """Récupérer une conversation"""
        try:
            conversation = request.env['gemini.conversation'].browse(conversation_id)
            if not conversation.exists():
                return {'success': False, 'error': 'Conversation non trouvée'}
            
            messages = [{
                'id': msg.id,
                'role': msg.role,
                'content': msg.content,
                'created_date': msg.created_date.isoformat(),
                'response_time': msg.response_time,
            } for msg in conversation.message_ids]
            
            return {
                'success': True,
                'conversation': {
                    'id': conversation.id,
                    'title': conversation.title,
                    'created_date': conversation.created_date.isoformat(),
                    'status': conversation.status,
                    'message_count': conversation.message_count,
                },
                'messages': messages
            }
        
        except Exception as e:
            _logger.exception(f"Erreur dans get_conversation: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @http.route('/gemini/list_conversations', type='json', auth='user')
    def list_conversations(self, **kwargs):
        """Lister les conversations de l'utilisateur"""
        try:
            conversations = request.env['gemini.conversation'].search([
                ('user_id', '=', request.env.user.id),
                ('status', '!=', 'closed')
            ], order='updated_date desc', limit=20)
            
            return {
                'success': True,
                'conversations': [{
                    'id': conv.id,
                    'title': conv.title,
                    'created_date': conv.created_date.isoformat(),
                    'updated_date': conv.updated_date.isoformat(),
                    'message_count': conv.message_count,
                    'last_message': conv.last_message,
                    'status': conv.status,
                } for conv in conversations]
            }
        
        except Exception as e:
            _logger.exception(f"Erreur dans list_conversations: {str(e)}")
            return {'success': False, 'error': str(e)}
