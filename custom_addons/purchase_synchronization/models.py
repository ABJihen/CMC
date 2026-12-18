# -*- coding: utf-8 -*-

from openerp import models, fields, api

class purchase_synchronization_target_server(models.Model):
    _name = 'purchase.synchronization.target.server'

    name = fields.Char(string="Name", size=100, required=True)
    partner_id = fields.Many2one('res.partner', string="Partner", required=True)
    host = fields.Char(string="Host", size=100, required=True)
    port = fields.Char(string="Port", size=10)
    db_name = fields.Char(string="Database", size=100, required=True)
    user = fields.Char(string="User", size=100, required=True)
    password = fields.Char(string="Password", size=100, required=True)

    _sql_constraints = [
        ('partner_unique',
         'UNIQUE(partner_id)',
         "Only one target server by partner"),
    ]