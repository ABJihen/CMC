# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning

class declaration(models.Model):
    _name = 'declaration'
    _inherit = ['declaration']
    _description = 'Declaration'

    name = fields.Char('Number', size=64, required=True)
    type = fields.Selection([
        ('cf', "CF"),
        ('e', "E"),
        ('sa', "SA"),
        ('se', "SE"),
        ('sn', "SN"),
        ('ss', "SS"),
        ('vn', "VN")
    ], string='Type of declaration', required=True)
   

