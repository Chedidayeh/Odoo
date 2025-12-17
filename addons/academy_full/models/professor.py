from odoo import models, fields, api

class AcademyProfessor(models.Model):
    _name = 'academy.professor'
    _description = 'Professeur'

    name = fields.Char("Nom du professeur", required=True)
    email = fields.Char("Email")
    course_ids = fields.One2many('academy.course', 'professor_id', string="Cours enseignés")
    is_available = fields.Boolean("Disponible", compute='_compute_availability', store=True)

    @api.depends('course_ids.start_date', 'course_ids.end_date')
    def _compute_availability(self):
        today = fields.Date.today()
        for prof in self:
            active = prof.course_ids.filtered(
                lambda c: c.start_date <= today <= (c.end_date or fields.Date.today())
            )
            prof.is_available = len(active) == 0