# -*- coding: utf-8 -*-

from openerp import models, fields, api

# class hr_training(models.Model):
#     _name = 'hr_training.hr_training'

#     name = fields.Char()

class event_event(models.Model):
    """Event"""
    _inherit = 'event.event'

    cost = fields.Float(string="Cost")
    organization = fields.Char(string='Organization')
    approval = fields.Selection([('ok', 'OK'), ('no', 'NO'), ], string='Approval', default='no')
    cv = fields.Selection([('ok', 'OK'), ('no', 'NO'), ], string='CV', default='no')
    program = fields.Selection([('ok', 'OK'), ('no', 'NO'), ], string='Program', default='no')
    presence = fields.Selection([('ok', 'OK'), ('no', 'NO'), ], string='Presence', default='no')
    certificate = fields.Selection([('ok', 'OK'), ('no', 'NO'), ], string='Certificate', default='no')
    invoice = fields.Selection([('ok', 'OK'), ('no', 'NO'), ], string='Invoice', default='no')