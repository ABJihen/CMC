# -*- coding: utf-8 -*-
# Copyright 2009-2017 Noviat.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from openerp import models, api, tools, fields, api, _
from datetime import datetime
import openerp.addons.decimal_precision as dp
# from openerp.addons.report_xls.utils import _render
import logging
_logger = logging.getLogger(__name__)

class transit_titre(models.Model):
    _inherit = 'transit.titre'
    
    bank_domicilation_id = fields.Many2one('res.bank', string='Bank',compute='_compute_banque', store=True) 
    domicilation_date =fields.Date("Domiciliation date",  readonly=True, states={'draft': [('readonly', False)]}) 
    
    #elated='partner_id.bank_domicilation_id'
    #@api.multi
    @api.depends('partner_id')
    def _compute_banque(self):
        if self.partner_id:
            if self.partner_id.resident=="N":
                self.bank_domicilation_id=self.partner_id.bank_domicilation_id
                
            if self.partner_id.resident=="R":
                self.bank_domicilation_id=self.partner_id.resident_bank_id