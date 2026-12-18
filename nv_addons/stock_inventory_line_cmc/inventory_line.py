from openerp import models, fields, api, _
from datetime import datetime
from openerp import models, tools,fields, api, _



class stock_non_inventory_line(models.Model):
    _name = "stock.non.inventory.line"
    _inherit = "stock.non.inventory.line"
    _auto = False




    loc_case = fields.Char('Case', size=16)
    loc_row = fields.Char('Row', size=16)
   


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'stock_non_inventory_line')
        cr.execute("""
                    CREATE OR REPLACE view stock_non_inventory_line AS (
                        SELECT 
                            p.id as id,
                            (select si.date  from stock_inventory_line l, stock_inventory si where l.inventory_id=si.id and l.product_id=p.id ORDER BY si.date DESC LIMIT 1 ) as last_inventory_date,
                            p.id as product_id,
                            p.default_code as default_code,
                            p.name_template as name_template,
                            pt.classe as classe,
                            pc.id as categ_id,
                            pt.loc_rack as loc_rack,
                            pt.loc_case as loc_case,
                            pt.loc_row as loc_row,
                            pt.currency_list_price as currency_list_price,
                            pt.uom_id as uom_id
                            
                        FROM product_product p
                            LEFT JOIN  product_template pt on (pt.id=p.product_tmpl_id) 
                            LEFT JOIN product_category pc on (pc.id=pt.categ_id)
                            LEFT JOIN product_uom pu on (pu.id=pt.uom_id)
                        ORDER BY
                            last_inventory_date DESC
                        

                       )
                """,)



















