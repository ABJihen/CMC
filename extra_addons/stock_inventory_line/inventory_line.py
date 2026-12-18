from openerp import models, fields, api, _
from datetime import datetime
from openerp import models, tools,fields, api, _

class stock_inventory_line(models.Model):
    _inherit = "stock.inventory.line"




    @api.one
    @api.depends('product_id')
    def _calc_total(self):
        sqlstr=""" SELECT COALESCE(sum(sm.product_qty),0)
                    FROM
              stock_move sm,
              stock_picking sp,
              stock_picking_type st
                    WHERE
                      sp.picking_type_id = st.id
                      and sm.picking_id = sp.id
                      and st.code ='incoming'
                      and sm.state = 'done'
                      and sm.date < %s
                      and (select extract('year' from sm.date)) = (select extract('year' from %s::date))
                      and sm.product_id = %s
            """
        self._cr.execute(sqlstr, (self.date, self.date, self.product_id.id, ))
        result = self._cr.fetchone()
        self.total_in = result[0] and result[0] or 0.0
        sqlstr1=""" SELECT COALESCE(sum(sm.product_qty),0)
                    FROM
              stock_move sm,
              stock_picking sp,
              stock_picking_type st
                    WHERE
                      sp.picking_type_id = st.id
                      and sm.picking_id = sp.id
                      and st.code ='outgoing'
                      and sm.state = 'done'
                      and sm.date < %s
                      and (select extract('year' from sm.date)) = (select extract('year' from %s::date))
                      and sm.product_id = %s
            """
        self._cr.execute(sqlstr1, (self.date, self.date, self.product_id.id, ))
        result1 = self._cr.fetchone()
        self.total_out = result1[0] and result1[0] or 0.0
        self.ecart_value = self.ecart * self.product_id.standard_price

    @api.one
    @api.depends('product_id')
    def _quantity_initial(self):
        sqlstr= (" SELECT COALESCE(l.product_qty,0), l.date, (select extract('year' from l.date))\n"
                 "FROM\n"
                 "stock_inventory_line l\n"
                 "WHERE \n"
                 "l.date <= %s \n"
                 "and (select extract('year' from l.date)) = ((select extract('year' from %s::date))-1)\n"
                 "and l.product_id = %s\n"
                 "ORDER BY \n"
                 "l.date DESC\n"
                 "FETCH FIRST 1 ROWS ONLY\n"
                 "\n")
        self._cr.execute(sqlstr, (self.date, self.date, self.product_id.id, ))
        result = self._cr.fetchone()
        if result:
            quantity_inventory = result[0] and result[0] or False
            date_inventory = result[1] and result[1] or False
            year = result[2] and result[2] or False
            date_inv = datetime(int(year), 01, 01)
            date_inv = datetime.strptime(str(date_inv), '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')
            sqlstr1= (" SELECT COALESCE(sum(sm.product_qty),0)\n"
                      "FROM\n"
                      "stock_move sm,\n"
                      "stock_picking sp,\n"
                      "stock_picking_type st\n"
                      "WHERE\n"
                      "sp.picking_type_id = st.id\n"
                      "and sm.picking_id = sp.id\n"
                      "and st.code ='incoming'\n"
                      "and sm.state = 'done'\n"
                      "and sm.date > %s\n"
                      "and sm.date < %s\n"
                      "and sm.product_id = %s\n")
            self._cr.execute(sqlstr1, (date_inventory, date_inv, self.product_id.id, ))
            result1 = self._cr.fetchone()
            quantity_in = result1[0] and result1[0] or 0.0

            sqlstr2= (" SELECT COALESCE(sum(sm.product_qty),0)\n"
                      "FROM\n"
                      "stock_move sm,\n"
                      "stock_picking sp,\n"
                      "stock_picking_type st\n"
                      "WHERE\n"
                      "sp.picking_type_id = st.id\n"
                      "and sm.picking_id = sp.id\n"
                      "and st.code ='outgoing'\n"
                      "and sm.state = 'done'\n"
                      "and sm.date > %s\n"
                      "and sm.date < %s\n"
                      "and sm.product_id = %s\n")
            self._cr.execute(sqlstr2, (date_inventory, date_inv, self.product_id.id, ))
            result2 = self._cr.fetchone()
            quantity_out = result2[0] and result2[0] or 0.0
            self.quantity_initial=quantity_inventory+(quantity_in-quantity_out)
        else:
            year = datetime.strptime(self.date, '%Y-%m-%d %H:%M:%S').strftime('%Y')
            date_inv = datetime(int(year), 01, 01)
            date_inv = datetime.strptime(str(date_inv), '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')
            sqlstr1= (" SELECT COALESCE(sum(sm.product_qty),0)\n"
                      "FROM\n"
                      "stock_move sm,\n"
                      "stock_picking sp,\n"
                      "stock_picking_type st\n"
                      "WHERE\n"
                      "sp.picking_type_id = st.id\n"
                      "and sm.picking_id = sp.id\n"
                      "and st.code ='incoming'\n"
                      "and sm.state = 'done'\n"
                      "and sm.date < %s\n"
                      "and sm.product_id = %s\n")
            self._cr.execute(sqlstr1, (date_inv, self.product_id.id, ))
            result1 = self._cr.fetchone()
            quantity_in = result1[0] and result1[0] or 0.0
            sqlstr2= (" SELECT COALESCE(sum(sm.product_qty),0)\n"
                      "FROM\n"
                      "stock_move sm,\n"
                      "stock_picking sp,\n"
                      "stock_picking_type st\n"
                      "WHERE\n"
                      "sp.picking_type_id = st.id\n"
                      "and sm.picking_id = sp.id\n"
                      "and st.code ='outgoing'\n"
                      "and sm.state = 'done'\n"
                      "and sm.date < %s\n"
                      "and sm.product_id = %s\n")
            self._cr.execute(sqlstr2, (date_inv, self.product_id.id, ))
            result2 = self._cr.fetchone()
            quantity_out = result2[0] and result2[0] or 0.0
            self.quantity_initial=quantity_in-quantity_out


    @api.one
    @api.depends('product_qty')
    def _calc_ecart(self):
        self.ecart=self.product_qty-self.theoretical_qty



    date = fields.Datetime(related='inventory_id.date',  string='Date',store=True)
    ecart = fields.Float(string='Ecart',compute='_calc_ecart', store=True)
    total_in = fields.Float(string='Total In',compute='_calc_total', store=False)
    total_out = fields.Float(string='Total Out',compute='_calc_total', store=False)
    ecart_value = fields.Float(string='Value Ecart',compute='_calc_total', store=False)
    quantity_initial = fields.Float(string='Quantity Initial',compute='_quantity_initial', store=False)



class stock_non_inventory_line(models.Model):
    _name = "stock.non.inventory.line"
    _description = "Stock Non Inventory Line"
    _auto = False



    last_inventory_date = fields.Datetime( string='Last Inventory Date')
    id = fields.Integer('ID')
    product_id = fields.Many2one('product.product', string='Product')
    default_code = fields.Char(related='product_id.default_code', string='Internal Reference')
    name_template = fields.Char(related='product_id.name_template', string='name')
    classe = fields.Many2one('product.category', string="Class")
    categ_id = fields.Many2one('product.category', 'Internal Category', required=True)
    loc_rack = fields.Char('Rack', size=16)
    currency_list_price = fields.Float(related='product_id.currency_list_price', string='List price')
    qty_available = fields.Float(related='product_id.qty_available', string='Qty Stock')
    uom_id = fields.Many2one('product.uom', 'Unit of Measure')
    standard_price = fields.Float(related='product_id.standard_price', String='Standard price')


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'stock_non_inventory_line')
        cr.execute("""
                    CREATE OR REPLACE view stock_non_inventory_line AS (
                        SELECT 
                            p.id as id,
                            (select si.date  from stock_inventory_line l, stock_inventory si where l.inventory_id=si.id and l.product_id=p.id LIMIT 1 ) as last_inventory_date,
                            p.id as product_id,
                            p.default_code as default_code,
                            p.name_template as name_template,
                            p.classe as classe,
                            pc.id as categ_id,
                            pt.loc_rack as loc_rack,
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



















