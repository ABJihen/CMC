
# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
from openerp import models, tools, fields, api, _
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning



class Wizard(models.TransientModel):
    """ To change payment term """

    _name = 'payment.term.wizard'
    _description = "Change payment term"


    payment_term = fields.Many2one('account.payment.term', string='Payment Terms',)

    @api.multi
    def change_payment_term(self):
        if self.payment_term:
            invoice = self.env['account.invoice'].browse(self.env.context.get('active_ids'))
            # change date _due in invoice
            invoice.payment_term =self.payment_term
            pterm_list = self.payment_term.compute(value=1, date_ref=invoice.date_invoice)[0]
            if pterm_list:
                for line in pterm_list:
                    invoice.date_due = line[0]

            else:
                raise except_orm(_('Insufficient Data!'),
                                 _('The payment term of supplier does not have a payment term line.'))
            # change date _due in account.move.line

            for move in invoice.move_id.line_id:
                res =self.payment_term.compute(value=1, date_ref=invoice.date_invoice)
                for line in res:
                    if move.date_maturity:
                        move.date_maturity=line[0][0]

