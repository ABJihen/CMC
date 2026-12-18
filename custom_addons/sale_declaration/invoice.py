# -*- coding: utf-8 -*-
from openerp import api, fields, models, _


class Invoice(models.Model):
    _inherit = 'account.invoice'

    sale_declaration_id = fields.Many2one('sale.declaration', string="Declaration")

