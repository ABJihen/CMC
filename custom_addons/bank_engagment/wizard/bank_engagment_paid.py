# -*- coding: utf-8 -*-

import datetime
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp

class bank_engagment_paid(models.TransientModel):
    _name = "bank.engagment.paid"

    @api.model
    def _get_default_amount(self):
        bank_engagment = self.env['bank.engagment'].browse(self._context.get('active_id'))
        return bank_engagment.cc_amount


    payment_date = fields.Date(string="Payment date", required=True)
    paid_amount = fields.Float(string="Paid Amount",digits=dp.get_precision('Account'), required=True, default=_get_default_amount)

    @api.multi
    def action_paid(self):
        bank_engagment = self.env['bank.engagment'].browse(self._context.get('active_id'))
        bank_engagment.write({'payment_date': self.payment_date,'paid_amount':self.paid_amount,'state': 'paid'})
