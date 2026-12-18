# -*- coding: utf-8 -*-
# Copyright 2009-2017 Noviat.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from openerp import models, api, tools, fields, api, _
from openerp.osv import fields as fields2
from datetime import datetime
# from openerp.addons.report_xls.utils import _render

class account_payment_term_resident(models.Model):
    _name = "account.payment.term.resident"
    
    name = fields.Char(string='Resident Payment Term')  
    
class res_partner(models.Model):
    _inherit = "res.partner"
    
    resident_bank_id = fields.Many2one('res.bank', string='Resident Bank')  
    resident_payment_term= fields.Many2one('account.payment.term.resident', string ='Resident Payment Term')
    
    