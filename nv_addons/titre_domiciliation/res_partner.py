# -*- coding: utf-8 -*-
# Copyright 2009-2017 Noviat.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from openerp import models, api, tools, fields, api, _
from datetime import datetime
import openerp.addons.decimal_precision as dp
# from openerp.addons.report_xls.utils import _render

class res_partner(models.Model):
    _inherit = "res.partner"
    
    bank_domicilation_id = fields.Many2one('res.bank', string='Bank')  
    
    