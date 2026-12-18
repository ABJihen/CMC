# -*- coding: utf-8 -*-

from openerp import api, fields, models, _


class sale_declaration(models.Model):
    _name = 'sale.declaration'
    _inherit='sale.declaration'
    _rec_name = 'num_declaration'
    
    type_selection = fields.Selection([ ('cf', 'CF'),('e', 'E'),('ea', 'EA'),('ee', 'EE'),('sa', 'SA'),('ss', 'SS'), ('va', 'VA'),('ve', 'VE'), ('vn', 'VN')],
                                      required=True)
    
    _sql_constraints = [
        ('num_declaration_unique',
         'UNIQUE(num_declaration, date_declaration)',
         "The number of declaration must be unique"),
    ]
    

class Invoice(models.Model):
    _inherit = 'account.invoice'
    

    sale_declaration_id_copy = fields.Many2one('sale.declaration', related='transit_titre_id.sale_declaration_id', string="Declaration")
