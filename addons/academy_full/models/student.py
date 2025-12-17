from odoo import models, fields

class AcademyStudent(models.Model):
    _name = 'academy.student'
    _description = 'Étudiant'
    _rec_name = 'name'

    name = fields.Char("Nom complet", required=True)
    age = fields.Integer("Âge")
    email = fields.Char("Email")
    biography = fields.Text("Biographie")
    country_id = fields.Many2one('res.country', string="Pays")
    course_ids = fields.Many2many('academy.course', string="Cours suivis")