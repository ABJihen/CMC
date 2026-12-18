# -*- coding: utf-8 -*-

from openerp import api, fields, models, _


class sale_declaration(models.Model):
    _name = 'sale.declaration'
    _rec_name = 'num_declaration'

    date_declaration = fields.Date(default=fields.Date.today, required=True)
    num_declaration = fields.Integer(required=True)
    type_selection = fields.Selection([('ee', 'EE'), ('ve', 'VE'), ('cf', 'CF'), ('ss', 'SS'),('ea', 'EA'),('va', 'VA'),('sa', 'SA')],
                                      required=True)

    transit_titre_ids = fields.One2many('transit.titre', 'sale_declaration_id', string="Transit Titre", readonly=True )

    invoice_ids = fields.One2many('account.invoice', 'sale_declaration_id', string="Invoices", readonly=True)

    _sql_constraints = [
        ('num_declaration_unique',
         'UNIQUE(num_declaration)',
         "The number of declaration must be unique"),
    ]
