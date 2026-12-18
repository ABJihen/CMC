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

from openerp.report import report_sxw
from openerp import models
from openerp.tools.translate import translate
from openerp.tools.translate import _

from datetime import datetime
import logging
_logger = logging.getLogger(__name__)


class instances(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(instances, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'getLines': self._lines_get,
            
        })
        self.context = context
        py_file = __name__.split('openerp.')[1].replace('.', '/') + '.py'
        self._ir_translation_name = py_file

    def _(self, src, lang):
        return translate(
            self.cr, self._ir_translation_name, 'code', lang, src) or src

    def set_context(self, objects, datas, ids, report_type=None):
        self.cpy = self.pool['res.company'].browse(
            self.cr, self.uid, datas['company_id'], context=self.context)
        self.report_date = datetime.strptime(
            datas['report_date'], '%Y-%m-%d').date()
        self.localcontext.update({
            'report_date':  datas['report_date'],
            'company': self.cpy,
        })
        # Use the default invoice address of the partner
        #new_objects = []
        super(instances, self).set_context(
            objects, datas, ids, report_type=report_type) 

    def _lines_get(self, mv):
        #_logger.info('objects :%s', mv)
        cr = self.cr
        uid = self.uid
        mv_obj = self.pool['stock.move']
        s_obj = self.pool['sale.order']
        
        lines = []
        for line in sorted((mv), key=lambda r: r['date_write']):
            #_logger.info('origin :%s', line.origin)
            sale_id= s_obj.search(cr, uid, [('name','=',line.origin)])[0]
            sale=s_obj.browse(cr, uid, sale_id)
            if line.state and line.state=='confirmed':
                state=_('En attente de disponibilite').encode('ascii')
            if line.state and line.state=='draft':
                state=_('Brouillon').encode('ascii')
            line1 = {
                'date': line.picking_id.date,
                'number': line.picking_id.name, 
                'ref': sale.client_order_ref if sale else '',                               
                'partner': line.picking_id.partner_id.name if line.picking_id.partner_id else '',
                'salesman':line.salesman_id.name if line.salesman_id else '',
                'classe':line.classe.name if line.classe else '',
                'categ':line.categ_id.display_name if line.categ_id else '',
                'supplier':line.supplier_id.name if line.supplier_id else '',
                'contact':line.contact_id.name if line.contact_id else '',
                'product':line.product_id.display_name if line.product_id else '',
                'product_uom_qty_sale':line.product_uom_qty_sale if line.product_uom_qty_sale > 0 else 0.0,
                'product_deliver_qty':line.product_deliver_qty if line.product_deliver_qty > 0 else 0.0,
                'product_qty':line.product_qty if line.product_qty > 0 else 0.0,
                'product_available_qty':line.product_available_qty if line.product_available_qty > 0 else 0.0,
                'confirmed_supplier_order': line.confirmed_supplier_order if line.confirmed_supplier_order > 0 else 0.0,
                'currency_list_price': line.currency_list_price if line.currency_list_price > 0 else 0.0 ,
                'standard_price': line.standard_price if line.standard_price > 0 else 0.0,
                'state': state if state else '' ,
            }  
            lines.append(line1)
            
        #_logger.info('lines 1 :%s', lines)
        return {'lines': lines,}

    


