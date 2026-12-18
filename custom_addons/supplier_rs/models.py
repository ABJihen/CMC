# -*- coding: utf-8 -*-

from openerp import models, fields, api
import openerp.addons.decimal_precision as dp


class AccountVoucher(models.Model):

    _inherit = "account.voucher"
    _name = "account.voucher"

    @api.depends('journal_id', 'gross_amount')
    def _calc_rs(self):
        if self.journal_id.rs_rate:
            self.rs_amount = self.gross_amount * self.journal_id.rs_rate

    tax_number = fields.Char(string='Tax Number', related="partner_id.tax_number", readonly=True)
    gross_amount = fields.Float(string='Gross amount', digits=dp.get_precision('Account'))
    rs_amount = fields.Float(string='Rs amount', compute="_calc_rs", digits=dp.get_precision('Account'))


class AccountJournal(models.Model):

    _inherit = "account.journal"
    _name = "account.journal"

    rs_rate = fields.Float(string='Rs Rate', digits=dp.get_precision('Account'))
