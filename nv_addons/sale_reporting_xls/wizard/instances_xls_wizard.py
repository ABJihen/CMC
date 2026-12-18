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
import logging
_logger = logging.getLogger(__name__)


class instances_xls_wizard(models.TransientModel):
    _inherit = 'order.customer.analysis'
    _description = 'Print Instances'

    def init(self, cr):
        """
        disable standard overdue print
        """
    
    # company_id not on UI in the current release of this module
    # user needs to switch to new company to send overdue letters
    # in multi-company environment
    company_id = fields.Many2one(
        'res.company', string='Company', readonly=True,
        default=lambda self: self._default_company())

    @api.model
    def _default_company(self):
        return self.env.user.company_id

    @api.multi
    def instances_print(self):
        company_id = self.company_id.id
        if datetime.strptime(self.from_date, '%Y-%m-%d %H:%M:%S').hour == 23:
            from_date = (datetime.strptime(self.from_date, '%Y-%m-%d %H:%M:%S') + timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            from_date = datetime.strptime(self.from_date, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')
        if datetime.strptime(self.to_date, '%Y-%m-%d %H:%M:%S').hour == 23:
            to_date = (datetime.strptime(self.to_date, '%Y-%m-%d %H:%M:%S') + timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            to_date = datetime.strptime(self.to_date, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')
        
        moves_obj = self.env['stock.move']

        report_date = fields.Datetime.context_timestamp(self, datetime.now()).date()
        report_date = report_date.strftime('%Y-%m-%d')
        domain = [
                    ('picking_id.picking_type_code', '=', 'outgoing'),
                    ('picking_id.state', 'not in', ('cancel', 'done')),
                    ('picking_id.name', 'not ilike', ('r')),
                    ('state', 'not in', ('cancel', 'done')),
                    ('date_write','>=', from_date),
                    ('date_write','<=',to_date)
                ]
        moves_ids = [x.id for x in moves_obj.search(domain)]
        datas = {
            'report_date': report_date,
            'ids':moves_ids,
            'company_id': company_id,
            
        }
        
        return {'type': 'ir.actions.report.xml',
                    'report_name': 'sale_reporting_xls.instances_xls',
                    'datas': datas}
