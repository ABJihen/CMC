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


class instances_xlsx_wizard(models.TransientModel):
    _inherit = 'order.customer.analysis'
    _description = 'Print Instances'
    

    @api.multi
    def instances_print(self):
        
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
                     ('picking_id.date','>=', from_date),
                    ('picking_id.date','<=',to_date)
                ]
        #moves_ids = [x.id for x in moves_obj.search(domain)]
        moves_ids = moves_obj.search(domain)
        #_logger.info('moves: %s', moves_ids)
        lines = []
        for move in sorted((moves_ids), key=lambda r: r['date_write']):
            sale_id= self.env['sale.order'].search([('name','=',move.origin)])
            if sale_id:
                sale=self.env['sale.order'].search([('name','=',move.origin)])[0]
            else:
                sale=False       
            if move.state and move.state=='confirmed':
                state=_('En attente de disponibilite').encode('ascii')
            if move.state and move.state=='draft':
                state=_('Brouillon').encode('ascii')
            data={
                'number': move.picking_id.name if move.picking_id.name else '',
                'date': time.strftime('%d/%m/%Y',time.strptime(move.picking_id.date, "%Y-%m-%d %H:%M:%S")),                                     
                'partner': move.picking_id.partner_id.name if move.picking_id.partner_id else '',
                'partner_ref': sale.client_order_ref if sale else '',             
                'salesman': move.salesman_id.name if move.salesman_id else '',
                'classe': move.classe.name if move.classe else '',
                'category': move.categ_id.display_name if move.categ_id else '',
                'supplier': move.supplier_id.name if move.supplier_id else '',
                'contact': move.contact_id.name if move.contact_id else '',
                'product': move.product_id.display_name if move.product_id else '',
                'product_qty_sale': move.product_uom_qty_sale if move.product_uom_qty_sale > 0 else 0.0,
                'product_deliver_qty': move.product_deliver_qty if move.product_deliver_qty > 0 else 0.0,
                'product_qty': move.product_qty if move.product_qty > 0 else 0.0,
                'product_available_qty': move.product_available_qty if move.product_available_qty > 0 else 0.0,
                'confirmed_supplier_order': move.confirmed_supplier_order if move.confirmed_supplier_order > 0 else 0.0,
                'currency_list_price': move.currency_list_price if move.currency_list_price > 0 else 0.0 ,
                'standard_price': move.standard_price if move.standard_price > 0 else 0.0,
                'state': state if state else '' ,
                }
            
            lines.append(data)
            #_logger.info('data: %s', data)
        #self.data['lines'] = lines
        
        #return self.env.ref('sale_reporting_xlsx.instances_xlsx').report_action(self,data={})
        #_logger.info('lines: %s', lines)
        return {'type': 'ir.actions.report.xml',
                    'report_name': 'sale_reporting_xlsx.instances_xlsx',
                    'datas': [(0,lines)]}
