## -*- coding: utf-8 -*-

from openerp import models, tools, fields, api, _


from openerp import _

import logging
_logger = logging.getLogger(__name__)




class report_stock_inventory_line_ecart(models.Model):
    _name = "report.stock.inventory.line.ecart"
    _auto = False

    
    
    date = fields.Date('Date', readonly=True)
    inventory_id= fields.Many2one('stock.inventory', 'Inventory',readonly=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    classe = fields.Many2one('product.category', 'Classe',  readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category', readonly=True)
    product_qty=fields.Float('Qty')
    theoretical_qty=fields.Float('Theoretical Qty')
    discrepancy_qty=fields.Float('Discrepancy Qty')
    discrepancy_percent=fields.Float('Discrepancy Persent')
    user_id= fields.Many2one('res.users', 'User',readonly=True)
    list_price=fields.Float('List Price', related='product_id.list_price')
    currency_list_price=fields.Float('currency list price', related='product_id.currency_list_price')
    last_purchase_price=fields.Float('last purchase price', related='product_id.last_purchase_price')
    standard_price=fields.Float('Standard Price', related='product_id.standard_price')
    loc_case=fields.Char('Case', related='product_id.loc_case')
    loc_rack=fields.Char('Rack', related='product_id.loc_rack')
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_stock_inventory_line_ecart')
        cr.execute("""
            CREATE OR REPLACE view report_stock_inventory_line_ecart AS (
               SELECT min(i.id) AS id,
                        date_trunc('day'::text,i.date)::date AS date,  
                        i.inventory_id, 
                        i.product_id, 
                        i.product_qty, 
                        i.theoretical_qty, 
                        i.categ_id,
                        pt.classe,
                        (i.product_qty-i.theoretical_qty) AS discrepancy_qty,
                        CASE WHEN i.theoretical_qty !=0  THEN ROUND(100* ABS((i.product_qty-i.theoretical_qty)/i.theoretical_qty),0)
                             WHEN (i.theoretical_qty=0 AND i.product_qty>0) THEN 100
                        END AS discrepancy_percent,
                        i.create_uid as user_id
                      FROM stock_inventory_line i
                      LEFT JOIN product_product pp ON i.product_id=pp.id
                      LEFT JOIN product_template pt ON pp.product_tmpl_id = pt.id
                      GROUP BY i.date, i.inventory_id, i.product_id, i.product_qty, i.theoretical_qty, i.categ_id, pt.classe, i.create_uid
                      ORDER BY i.date 
                            
               )
        """)
    
    
    
    