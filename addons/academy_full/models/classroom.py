from odoo import models, fields

class AcademyClassroom(models.Model):
    _name = 'academy.classroom'
    _description = 'Salle de classe'

    name = fields.Char("Nom/Numéro", required=True)
    capacity = fields.Integer("Capacité", default=30)
    location = fields.Char("Localisation")
    course_id = fields.Many2one('academy.course', string="Cours")
    has_projector = fields.Boolean("Projecteur")