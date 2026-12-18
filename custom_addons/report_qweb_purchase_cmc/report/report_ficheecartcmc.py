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

import time
from openerp.osv import osv
from openerp.report import report_sxw


class fiche_ecart_print(report_sxw.rml_parse):
   

    def __init__(self, cr, uid, name, context):
        super(fiche_ecart_print, self).__init__(cr, uid, name, context=context)       
        self.localcontext.update({
            'time': time,
            'quantity_in':self._quantity_in,
            'quantity_out':self._quantity_out,           
        })
        
    def _quantity_in(self, stock_move_ids): 
        res_in = 0.0
        for line in stock_move_ids :
            if 'return' not in line.picking_id.name and 'retour' not in line.picking_id.name and line.picking_id.state == 'done':
                res_in = res_in + line.product_uom_qty
        return res_in 
        
    def _quantity_out(self, stock_move_ids): 
        res_out = 0.0
        for line in stock_move_ids :
            if 'return' in line.picking_id.name or 'retour' in line.picking_id.name and line.picking_id.state == 'done':
                res_out = res_out + line.product_uom_qty
        return res_out   

class report_fiche_ecart_print(osv.AbstractModel):
    _name = 'report.report_qweb_purchase_cmc.report_ficheecartcmc'
    _inherit = 'report.abstract_report'
    _template = 'report_qweb_purchase_cmc.report_ficheecartcmc'
    _wrapped_report_class = fiche_ecart_print
