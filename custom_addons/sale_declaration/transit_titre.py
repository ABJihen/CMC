# -*- coding: utf-8 -*-
from openerp import api, fields, models, _


class TransitTitre(models.Model):
    _inherit = 'transit.titre'

    sale_declaration_id = fields.Many2one('sale.declaration', string="Declaration")


