from odoo import models, fields, api
from odoo.exceptions import ValidationError

class AcademyCourse(models.Model):
    _name = 'academy.course'
    _description = 'Cours'

    name = fields.Char("Nom du cours", required=True)
    description = fields.Text("Description")
    start_date = fields.Date("Date de début")
    end_date = fields.Date("Date de fin")
    professor_id = fields.Many2one('academy.professor', string="Professeur")
    student_ids = fields.Many2many('academy.student', string="Étudiants")
    classroom_ids = fields.One2many('academy.classroom', 'course_id', string="Salles")

    # Mini-fonction 1 : limiter le nombre d'étudiants
    @api.constrains('student_ids', 'classroom_ids')
    def _check_capacity(self):
        for course in self:
            total_capacity = sum(course.classroom_ids.mapped('capacity'))
            if len(course.student_ids) > total_capacity:
                raise ValidationError(
                    f"Impossible ! La capacité totale des salles ({total_capacity}) "
                    f"est inférieure au nombre d'étudiants ({len(course.student_ids)})"
                )