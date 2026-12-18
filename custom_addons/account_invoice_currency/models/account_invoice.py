# -*- coding: utf-8 -*-
##############################################################################
#
# Copyright (C) 2004-2011
#     Pexego Sistemas Informáticos. (http://pexego.es)
#     Zikzakmedia S.L. (http://zikzakmedia.com)
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
from openerp import models, fields, api
import openerp.addons.decimal_precision as dp


class AccountInvoice(models.Model):
    _inherit = "account.invoice"

    @api.one
    @api.depends('amount_total', 'amount_untaxed', 'amount_tax',
                 'currency_id', 'move_id')
    def _cc_amount_all(self):

        if self.company_id.currency_id == self.currency_id:
            self.cc_amount_untaxed = self.amount_untaxed
            self.cc_amount_tax = self.amount_tax
            self.cc_amount_total = self.amount_total
            self.sale_rate =1
        else:
            self.cc_amount_untaxed = 0.0
            self.cc_amount_tax = 0.0
            self.cc_amount_total = 0.0
            self.sale_rate = 0.0
            # It could be computed only in open or paid invoices with a
            # generated account move
            if self.move_id:
                # Accounts to compute amount_untaxed
                line_accounts = set([x.account_id.id for x in
                                     self.invoice_line])
                # Accounts to compute amount_tax
                tax_accounts = set([x.account_id.id for x in
                                    self.tax_line if x.amount != 0])
                # The company currency amounts are the debit-credit
                # amounts in the account moves
                for line in self.move_id.line_id:
                    if line.account_id.id in line_accounts:
                        self.cc_amount_untaxed += line.debit - line.credit
                    if line.account_id.id in tax_accounts:
                        self.cc_amount_tax += line.debit - line.credit
                if self.type in ('out_invoice', 'in_refund'):
                    self.cc_amount_untaxed = -self.cc_amount_untaxed
                    self.cc_amount_tax = -self.cc_amount_tax
                self.cc_amount_total = (self.cc_amount_tax +
                                        self.cc_amount_untaxed)


                if self.company_id.currency_id == self.currency_id:
                    self.sale_rate=1
                elif self.type in ('out_invoice','out_refund'):
                    if(self.date_invoice):
                        date_ctx =  self.date_invoice
                    else:
                        date_ctx = time.strftime('%Y-%m-%d')
                    currency_rate=self.currency_id.get_sale_currency_rate(date_ctx)
                    self.sale_rate=currency_rate

    @api.one
    def _cc_residual(self):
        if self.company_id.currency_id == self.currency_id:
            self.cc_residual = self.residual
        else:
            if self.type == 'out_invoice':
                rate = self.sale_rate
            else:
                rate = self.cc_amount_total / self.amount_total if self.amount_total > 0 else 1
            self.cc_residual = self.residual * rate

    cc_amount_untaxed = fields.Float(
        compute="_cc_amount_all", digits=dp.get_precision('Account'),
        string='Company Cur. Untaxed', store=True,
        help="Invoice untaxed amount in the company currency (useful when "
             "invoice currency is different from company currency).")
    cc_amount_tax = fields.Float(
        compute="_cc_amount_all", digits=dp.get_precision('Account'),
        string='Company Cur. Tax', store=True,
        help="Invoice tax amount in the company currency (useful when invoice "
             "currency is different from company currency).")
    cc_amount_total = fields.Float(
        compute="_cc_amount_all", digits=dp.get_precision('Account'),
        string='Company Cur. Total', store=True,
        help="Invoice total amount in the company currency (useful when "
             "invoice currency is different from company currency).")
    sale_rate = fields.Float(
        compute="_cc_amount_all", digits=(12,6),
        string='Sale Rate', store=True,
        help="Invoice total amount in the company currency (useful when "
             "invoice currency is different from company currency).")
    cc_residual = fields.Float(
        compute="_cc_residual", digits=dp.get_precision('Account'),
        string='Company Cur. Balance',
        help="Invoice balance in the company currency (useful when "
             "invoice currency is different from company currency).")