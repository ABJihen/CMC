# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
from datetime import datetime

class overdue_payment_xls_wizard(models.TransientModel):
    _inherit = 'overdue.payment.wizard'

    @api.multi
    def xls_export(self):
        context = self._context
        if context.get('xls_export'):
            company_id = self.company_id.id
            partner_select = self.partner_select
            account_select = self.account_select
            currency_select = self.currency_select
            partner_mod = self.env['res.partner']

            report_date = fields.Datetime.context_timestamp(
                self, datetime.now()).date()
            report_date = report_date.strftime('%Y-%m-%d')
            if partner_select == 'select':
                partner_ids = self._context.get('active_ids', [])
            else:
                partner_ids = [x.id for x in partner_mod.search([])]
            overdue_partners, open_moves = partner_mod._get_overdue_partners(
                report_date, company_id, partner_ids, account_select)
            # if not overdue_partners:
            #     raise Warning(
            #         _('No Data Available'),
            #         _('No records found for your selection!'))

            datas = {
                'ids': overdue_partners.ids,
                'report_date': report_date,
                'company_id': company_id,
                'currency_select':currency_select,
                'open_moves': open_moves,
            }

            return {'type': 'ir.actions.report.xml',
                    'report_name': 'account_overdue_xls.overdue_payment_xls',
                    'datas': datas}
        else:
            return super(overdue_payment_xls_wizard, self).overdue_payment_print()