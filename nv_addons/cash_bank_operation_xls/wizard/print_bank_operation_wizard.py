# -*- coding: utf-8 -*-
##############################################################################
#
#    Odoo, Open Source Management Solution
#
#    Copyright (c) 2009-2016 Noviat nv/sa (www.noviat.com).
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

from openerp import models, fields, api, _
from openerp.exceptions import Warning
from datetime import datetime
import logging
_logger = logging.getLogger(__name__)


class cash_payment_wizard(models.TransientModel):
    _name = 'cash.payment.wizard'
    _description = 'Print Cash Payment'

    def init(self, cr):
        """
        disable standard overdue print
        """
        '''cr.execute(
            "UPDATE ir_values "
            "SET key2='#client_print_multi' "
            "WHERE name='Due Payments' "
            "AND model='res.partner' "
            "AND value LIKE 'ir.actions.report.xml,%' "
            "AND key2='client_print_multi';")'''

    cash_select = fields.Selection([
        ('all', 'All Cash Payments'),
        ('select', 'Selected Cash Payments'),
        ], string='Cash Payments', required=True,
        default=lambda self: self._default_cash_payments_select())
    
    # company_id not on UI in the current release of this module
    # user needs to switch to new company to send overdue letters
    # in multi-company environment
    company_id = fields.Many2one(
        'res.company', string='Company', readonly=True,
        default=lambda self: self._default_company())

    @api.model
    def _default_cash_payments_select(self):
        return 'select'

    @api.model
    def _default_company(self):
        return self.env.user.company_id

    @api.multi
    def cash_payment_print(self):
        company_id = self.company_id.id
        cash_select = self.cash_select
        bank_mod = self.env['account.bank.statement']

        report_date = fields.Datetime.context_timestamp(
            self, datetime.now()).date()
        report_date = report_date.strftime('%Y-%m-%d')
        if cash_select == 'select':
            cash_ids = self._context.get('active_ids', [])
        else:
            cash_ids = [x.id for x in bank_mod.search([])]
        '''cash = bank_mod._get_overdue_partners(
            report_date, company_id, cash_ids)'''
        # if not overdue_partners:
        #     raise Warning(
        #         _('No Data Available'),
        #         _('No records found for your selection!'))
        #_logger.info('cash_ids: %s', cash_ids)
        datas = {
            'report_date': report_date,
            'ids':cash_ids,
            'company_id': company_id,
            
        }
        
        return {'type': 'ir.actions.report.xml',
                    'report_name': 'cash_bank_operation_xls.cash_payment_xls',
                    'datas': datas}
