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

from openerp import models,fields, api, _
from datetime import date

class account_partner(models.TransientModel):
    _name = 'account.partner'
    _description = 'Account partner'

    date_account = fields.Date('Date',default=fields.Date.today())

    @api.multi
    def xls_export(self):
        return self.check_report()


    def _build_contexts(self, data):
        result = {}
        result['date_from'] = data['form']['date_account'] or False
        return result

    @api.multi
    def pre_print_report(self, data):
        data['form'].update(self.read(['date_account'])[0])
        return data

    @api.multi
    def _print_report(self, data):
        data = self.pre_print_report(data)
        records = self.env[data['model']].browse(data.get('ids', []))
        if self._context.get('xls_export'):
            return {'type': 'ir.actions.report.xml',
                    'report_name': 'partner_cmc.report_account_partner_xls',
                    'datas': data}
        else:
            return self.env['report'].get_action(records, 'partner_cmc.report_account_partner', data=data)

    @api.multi
    def check_report(self):
        self.ensure_one()
        data = {}
        data['ids'] = self.env.context.get('active_ids', [])
        data['model'] = self.env.context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read(['date_account'])[0]
        used_context = self._build_contexts(data)
        data['form']['used_context'] = dict(used_context, lang=self.env.context.get('lang', 'fr_FR'))
        return self._print_report(data)



