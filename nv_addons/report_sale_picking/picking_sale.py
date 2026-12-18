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

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp


# vue union report turnover salesmen to display the null turnover
class report_pickings_turnover(models.Model):
    
    _name = "report.pickings.turnover"
    _description = "BL Sales Statistics"
    _auto = False
     
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'),('02','February'),('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    partner_id = fields.Many2one('res.partner', 'Partner')
    state_id =fields.Many2one('res.country.state', 'State', related='partner_id.state_id', readonly=True)
    picking_id = fields.Many2one('stock.picking', 'Picking')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    classe = fields.Many2one('product.category', 'Product Category',  readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category', readonly=True)
    product_qty=fields.Float('Qty')
    product_confirmed_qty=fields.Float('Confirmed Qty')
    price=fields.Float('Price Unit')
    total=fields.Float('Amount (EUR)')
    cc_total=fields.Float('Amount (TND)')
    sm_id=fields.Integer('ID')
    
            
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_pickings_turnover')
        cr.execute("""
            CREATE OR REPLACE view report_pickings_turnover AS (
               SELECT min(s.id) AS id,
              		  s.sm_id AS sm_id,
                      s.date AS date,
                      s.year AS year,
                      s.month AS month,
                      s.picking_id AS picking_id,
                      s.product_qty AS product_qty,
                      s.product_confirmed_qty AS product_confirmed_qty,
                      s.price AS price,
                      s.total AS total,
                      s.partner_id AS partner_id,
                      s.product_id AS product_id,
                      s.categ_id AS categ_id, 
                      s.classe AS classe,
                      CASE WHEN s.sale_rate IS NOT NULL THEN ROUND(s.sale_rate*total,3)
                           ELSE ROUND(s.current_rate*total,3)
                           END AS cc_total

                  FROM (
                      SELECT min(sm.id) AS id, sm.id AS sm_id,
                                  date_trunc('day'::text, sm.date)::date AS date,
                                  to_char(date_trunc('day', sm.date), 'YYYY') as year,
                                  to_char(date_trunc('day',sm.date), 'MM') as month,
                                  sm.picking_id AS picking_id,
                                  sm.product_uom_qty AS product_qty, 
                                  sm.product_confirmed_qty AS product_confirmed_qty,
                                  CASE WHEN sp.picking_type_id=2 THEN ROUND(sl.price_unit * (1::numeric - sl.discount / 100::numeric),3)
                                   ELSE ROUND(-1*sl.price_unit * (1::numeric - sl.discount / 100::numeric),3)
                                  END AS price,
                                  CASE WHEN sp.picking_type_id=2 THEN ROUND(sm.product_qty*(sl.price_unit * (1::numeric - sl.discount / 100::numeric)),3)
                                   ELSE ROUND(-1*sm.product_qty*(sl.price_unit * (1::numeric - sl.discount / 100::numeric)),3)
                                  END AS total, 
                                  sm.partner_id AS partner_id,
                                  sm.product_id AS product_id ,
                                  pt.categ_id AS categ_id,
                                  pt.classe AS classe,
                                  ai.sale_rate AS sale_rate, 
                                  sr.sale_currency_rate  AS current_rate 

                                     FROM stock_move sm
                                   LEFT JOIN stock_picking sp ON sm.picking_id = sp.id
                                       LEFT JOIN product_product pp ON sm.product_id = pp.id
                                       LEFT JOIN product_template pt ON pp.product_tmpl_id = pt.id
                                       LEFT JOIN procurement_order po ON sm.procurement_id = po.id
                                       LEFT JOIN sale_order_line sl ON po.sale_line_id = sl.id
                                       LEFT JOIN account_invoice_line il ON sm.invoice_line_id  = il.id
                                       LEFT JOIN account_invoice ai ON il.invoice_id  = ai.id
                                       LEFT JOIN res_sale_currency_rate sr ON sr.date_sale_currency_rate= (SELECT  MAX(date_sale_currency_rate) FROM res_sale_currency_rate)
                                         WHERE sm.state='done'
                                         AND sp.date_done >= date_trunc('year', now())::date
                                         AND ((sp.picking_type_id=2 AND sp.name like '%B%') OR (sp.picking_type_id=1 AND sp.name like '%R%')) 
                                         GROUP BY sm.id, sm.date, sm.picking_id, sm.product_uom_qty ,sm.product_confirmed_qty, sp.picking_type_id, 
                                          sl.price_unit, sl.discount, sm.partner_id, sm.product_id, ai.sale_rate , sr.sale_currency_rate, pt.categ_id, pt.classe
                                         ORDER BY sm.date) s
                  GROUP BY s.sm_id, s.date, s.year, s.month, s.picking_id, s.product_qty, s.product_confirmed_qty, s.price, s.total, s.partner_id, s.product_id, s.sale_rate , s.current_rate, s.categ_id, s.classe
                  ORDER BY s.date   
        
               )
        """)


    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
