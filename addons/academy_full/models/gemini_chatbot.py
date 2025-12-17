from odoo import models, fields, api
from odoo.exceptions import UserError
import google.generativeai as genai
from datetime import datetime
import json

class GeminiChatbot(models.Model):
    _name = 'gemini.chatbot'
    _description = 'Gestionnaire de Chatbot Gemini'
    _rec_name = 'name'

    name = fields.Char(string="Nom du Chatbot", required=True, default="Gemini Académie")
    api_key = fields.Char(string="Clé API Google", required=True, help="Votre clé API Google Gemini")
    model_name = fields.Selection([
        ('gemini-1.5-pro', 'Gemini 1.5 Pro'),
        ('gemini-1.5-flash', 'Gemini 1.5 Flash'),
        ('gemini-pro', 'Gemini Pro'),
    ], string="Modèle", default='gemini-1.5-flash', required=True)
    
    system_prompt = fields.Text(
        string="Prompt Système",
        default="""Tu es un assistant virtuel pour l'académie. Tu dois:
- Répondre aux questions sur les cours disponibles
- Aider les étudiants à s'inscrire
- Fournir des informations sur les professeurs
- Donner des détails sur les salles de classe
- Être poli et professionnel
- Répondre en français
- Si une question n'est pas liée à l'académie, rediriger poliment vers les services concernés""",
        help="Instructions pour le comportement du chatbot"
    )
    
    temperature = fields.Float(
        string="Température",
        default=0.7,
        help="Entre 0 (déterministe) et 1 (créatif)"
    )
    
    max_tokens = fields.Integer(
        string="Max Tokens",
        default=500,
        help="Longueur maximale des réponses"
    )
    
    active = fields.Boolean(string="Actif", default=True)
    created_date = fields.Datetime(string="Date de création", default=fields.Datetime.now)
    
    conversation_ids = fields.One2many('gemini.conversation', 'chatbot_id', string="Conversations")
    total_conversations = fields.Integer(string="Total Conversations", compute="_compute_total_conversations")
    
    def _compute_total_conversations(self):
        for record in self:
            record.total_conversations = len(record.conversation_ids)
    
    @api.model
    def test_connection(self):
        """Tester la connexion API Gemini"""
        chatbot = self.env['gemini.chatbot'].search([], limit=1)
        if not chatbot:
            raise UserError("Aucun chatbot Gemini configuré")
        
        if not chatbot.api_key:
            raise UserError("Clé API Gemini non configurée")
        
        try:
            genai.configure(api_key=chatbot.api_key)
            model = genai.GenerativeModel(chatbot.model_name)
            response = model.generate_content("Dis 'Connexion réussie'")
            return {
                'success': True,
                'message': 'Connexion réussie',
                'response': response.text
            }
        except Exception as e:
            raise UserError(f"Erreur de connexion: {str(e)}")


class GeminiConversation(models.Model):
    _name = 'gemini.conversation'
    _description = 'Conversation Gemini'
    _rec_name = 'title'

    title = fields.Char(string="Titre", compute="_compute_title", store=True)
    chatbot_id = fields.Many2one('gemini.chatbot', string="Chatbot", required=True, ondelete='cascade')
    student_id = fields.Many2one('academy.student', string="Étudiant")
    user_id = fields.Many2one('res.users', string="Utilisateur", default=lambda self: self.env.user)
    
    message_ids = fields.One2many('gemini.message', 'conversation_id', string="Messages")
    message_count = fields.Integer(string="Nombre de messages", compute="_compute_message_count")
    
    created_date = fields.Datetime(string="Date de création", default=fields.Datetime.now)
    updated_date = fields.Datetime(string="Dernière mise à jour", default=fields.Datetime.now)
    
    status = fields.Selection([
        ('active', 'Actif'),
        ('archived', 'Archivé'),
        ('closed', 'Fermé'),
    ], string="Statut", default='active')
    
    last_message = fields.Text(string="Dernier message", compute="_compute_last_message")
    
    @api.depends('message_ids')
    def _compute_message_count(self):
        for record in self:
            record.message_count = len(record.message_ids)
    
    @api.depends('student_id', 'user_id')
    def _compute_title(self):
        for record in self:
            if record.student_id:
                record.title = f"Conv. {record.student_id.name} - {record.created_date.strftime('%d/%m/%Y')}"
            elif record.user_id:
                record.title = f"Conv. {record.user_id.name} - {record.created_date.strftime('%d/%m/%Y')}"
            else:
                record.title = f"Conversation {record.created_date.strftime('%d/%m/%Y %H:%M')}"
    
    @api.depends('message_ids')
    def _compute_last_message(self):
        for record in self:
            if record.message_ids:
                last_msg = record.message_ids[-1]
                record.last_message = last_msg.content[:100] if last_msg.content else ""
            else:
                record.last_message = ""
    
    def get_conversation_history(self):
        """Retourner l'historique de la conversation formaté pour Gemini"""
        history = []
        for message in self.message_ids:
            history.append({
                'role': message.role,
                'content': message.content,
                'timestamp': message.created_date.isoformat()
            })
        return history


class GeminiMessage(models.Model):
    _name = 'gemini.message'
    _description = 'Message Gemini'
    _rec_name = 'content'

    conversation_id = fields.Many2one('gemini.conversation', string="Conversation", required=True, ondelete='cascade')
    role = fields.Selection([
        ('user', 'Utilisateur'),
        ('assistant', 'Assistant'),
    ], string="Rôle", required=True)
    
    content = fields.Text(string="Contenu", required=True)
    created_date = fields.Datetime(string="Date", default=fields.Datetime.now)
    
    # Métadonnées
    tokens_used = fields.Integer(string="Tokens utilisés")
    response_time = fields.Float(string="Temps de réponse (s)")
    
    @api.model
    def create_message(self, conversation_id, role, content, tokens=0, response_time=0):
        """Créer un message"""
        return self.create({
            'conversation_id': conversation_id,
            'role': role,
            'content': content,
            'tokens_used': tokens,
            'response_time': response_time,
        })
