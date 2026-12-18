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
from decimal import *
from datetime import datetime
from datetime import date


class fiche_instance_print(report_sxw.rml_parse):
   

    def __init__(self, cr, uid, name, context):
        super(fiche_instance_print, self).__init__(cr, uid, name, context=context)       
        self.localcontext.update({
            'lines':self._lines,
            'get_date': self.get_date, #Add this line in self.localcontext.update dictionary
                   
        })
        
    def get_date(self, date):
        return datetime.strptime(date, '%Y-%m-%d %H:%M:%S.%f').strftime('%d-%m-%Y')
      
    def _lines(self,picking_id):
        pick_obj=self.pool.get('stock.picking')
        moves_product_ids = []
        if picking_id:
            for pick in self.pool.get('stock.picking').browse(self.cr, self.uid, [picking_id], context=None):
                for move in pick.move_lines:
                    moves_product_ids = moves_product_ids + [move.product_id.id]
        pick_ids = pick_obj.search(self.cr, self.uid, [('name','ilike', '%nstance%'),('state', 'not in', ['cancel', 'done'])], context=None)
        r3 = []
        if pick_ids and picking_id:
            self.cr.execute("select sp.name, sp.create_date, rp.name, p.default_code, move.product_uos_qty "
                                " from res_partner rp, stock_picking sp,stock_move move,product_product p, stock_picking_type t "
                                " where sp.picking_type_id = t.id and t.code ='outgoing' and sp.partner_id=rp.id "
                                " and move.picking_id=sp.id and p.id=move.product_id "
                                " and move.product_id in (select move.product_id from stock_move move,stock_picking sp "
                                " where sp.id=move.picking_id and sp.id = %s) and sp.id in %s AND move.product_id in %s and move.state!='cancel'"
                                "order by sp.create_date DESC ",(picking_id,tuple(pick_ids),tuple(moves_product_ids)))
            r1=self.cr.fetchall()
            self.cr.execute("select sp.name, sp.create_date, rp.name, p.default_code, move.product_uos_qty"
                            " from res_partner rp, stock_picking sp, stock_move move,product_product p, stock_picking_type t"
                            " where rp.id=sp.partner_id and p.id=move.product_id and sp.id=move.picking_id "
                            " and sp.backorder_id IS NULL and sp.picking_type_id = t.id and t.code ='outgoing' and sp.state not in ('cancel', 'done')"
                            " and sp.create_date < %s AND move.product_id in %s and move.state!='cancel'"
                            "order by sp.create_date DESC ", (date.today(),tuple(moves_product_ids)))
            r2=self.cr.fetchall()
            r3=r1+r2
        return r3

       # return self.cr.fetchall()
class report_fiche_instance_print(osv.AbstractModel):
    _name = 'report.report_qweb_purchase_cmc.report_instancecmc'
    _inherit = 'report.abstract_report'
    _template = 'report_qweb_purchase_cmc.report_instancecmc'
    _wrapped_report_class = fiche_instance_print