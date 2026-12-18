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
from openerp.report import report_sxw

class stock_inventory(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(stock_inventory, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
             'time': time,
             'lines':self._lines,
        })             

       
    def _lines(self,o):
      self.cr.execute("select product_product.default_code, product_template.baracode_cmc, product_product.name_template, "
                      "product_template.loc_rack, stock_inventory_line.theoretical_qty , stock_inventory_line.product_qty  "
                      "from product_product, product_template, stock_inventory_line, stock_inventory "
                      "where stock_inventory_line.product_id=product_product.id and product_product.product_tmpl_id=product_template.id "
                      "and  stock_inventory_line.inventory_id=stock_inventory.id and  stock_inventory.id= %s order by product_product.default_code ASC", (o.id,))
      return self.cr.fetchall()

report_sxw.report_sxw(
    'report.stock.inventory',
    'stock.inventory',
    'addons/inventory_cmc/report/stock_inventory.rml',
    parser=stock_inventory,
    header='internal'
)
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
