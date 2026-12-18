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
from datetime import datetime,timedelta
import time

import logging
_logger = logging.getLogger(__name__)


class partner_turnover_xlsx_wizard(models.TransientModel):
    _name = 'partner.turnover.xlsx.wizard'
    _description = 'Print Partner Turnover'
    
    from_date = fields.Date('From',default=time.strftime('%Y-01-01'))
    to_date = fields.Date('To',default= time.strftime('%Y-12-31'))
    

    @api.multi
    def turnover_print(self):
        if datetime.strptime(self.from_date, '%Y-%m-%d').hour == 23:
            from_date = (datetime.strptime(self.from_date, '%Y-%m-%d') + timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            from_date = datetime.strptime(self.from_date, '%Y-%m-%d').strftime('%Y-%m-%d')
        if datetime.strptime(self.to_date, '%Y-%m-%d').hour == 23:
            to_date = (datetime.strptime(self.to_date, '%Y-%m-%d') + timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            to_date = datetime.strptime(self.to_date, '%Y-%m-%d').strftime('%Y-%m-%d')
        
        moves_obj = self.env['account.invoice']

        report_date = fields.Datetime.context_timestamp(self, datetime.now()).date()
        report_date = report_date.strftime('%Y-%m-%d')
        domain = [
                    ('type', 'in', ('out_invoice','out_refund')),
                    ('state', 'not in', ('cancel', 'done')),
                    ('date_invoice','>=', from_date),
                    ('date_invoice','<=',to_date)
                ]
        #moves_ids = [x.id for x in moves_obj.search(domain)]
        inv_ids = moves_obj.search(domain)
        #_logger.info('moves: %s', sorted((inv_ids), key=lambda r: r['partner_id']))
        lines = []
        for inv in sorted((inv_ids), key=lambda r: r['partner_id']):
            if inv.partner_id.resident and inv.partner_id.resident=='R':
                resident=_('Resident')
                bank=inv.partner_id.resident_bank_id.name if inv.partner_id.resident_bank_id else ''
            if inv.partner_id.resident and inv.partner_id.resident=='N':
                resident=_('Non Resident')
                bank=inv.partner_id.bank_domicilation_id.name if inv.partner_id.bank_domicilation_id else ''
            if inv.type=='out_invoice':
                amount_total = inv.amount_total
                cc_amount_total = inv.cc_amount_total
            else:
                amount_total = (-1)*inv.amount_total
                cc_amount_total = (-1)*inv.cc_amount_total
            if inv.partner_id.name not in map(lambda x: x.get('partner', None), lines):      
                
                data={
                    'partner': inv.partner_id.name if inv.partner_id else '',
                    'resident': resident if resident else '',
                    'amount_total': amount_total,
                    'cc_amount_total': cc_amount_total,
                    'bank': bank if bank else '',
                    'payment': inv.partner_id.resident_payment_term.name if inv.partner_id.resident_payment_term else '',
                    }
                
                lines.append(data)
            else:
                for line in lines:
                    if inv.partner_id.name==line['partner']:
                        line.update(
                                    {'amount_total': line['amount_total']+amount_total,
                                     'cc_amount_total': line['cc_amount_total']+cc_amount_total})
            #_logger.info('data: %s', data)
            #_logger.info('lines: %s', lines)
        #self.data['lines'] = lines
        
        #return self.env.ref('sale_reporting_xlsx.instances_xlsx').report_action(self,data={})
        #_logger.info('lines: %s', lines)
        lines = sorted(lines, key=lambda d: d['partner'])
        return {'type': 'ir.actions.report.xml',
                    'report_name': 'partner_turnover_xlsx.partner_turnover_xlsx',
                    'datas': [(0,lines)]}
