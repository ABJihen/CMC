from openerp import models, tools, fields, api, _
from datetime import datetime
import openerp.addons.decimal_precision as dp

class stock_value(models.Model):
    _name = 'stock.value'
    _description = "stock value"
    _auto = False
    _order = 'date asc'




    company_id = fields.Many2one('res.company', 'Company')
    product_id = fields.Many2one('product.product', 'Product', required=True)
    product_categ_id = fields.Many2one('product.category', 'Product Category', required=True)
    product_classe_id = fields.Many2one('product.category', 'Product Classe', required=True)
    quantity = fields.Float('Product Quantity')
    cc_stock_value = fields.Float('CC Stock Value',digits=dp.get_precision('Account'))
    standard_price = fields.Float('Standard price',digits=dp.get_precision('Account'))
    date = fields.Datetime('Operation Date')


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'stock_value')

        cr.execute("""
            CREATE OR REPLACE VIEW stock_value AS (
            SELECT pp.id as id,
                    pp.id as product_id,
                    pt.categ_id AS product_categ_id,
                    pt.classe AS product_classe_id,
                    (select sum(sq.qty) from stock_quant sq , stock_location sl where sq.location_id=sl.id and  sl.usage='internal' and product_id=pp.id) as quantity,
                    CURRENT_DATE as date,
                    round(cast(((select ip.value_float from ir_property ip where ip.name='standard_price' AND ip.res_id=CONCAT('product.template,',pt.id) order by id desc limit 1) * (select sum(sq.qty) from stock_quant sq , stock_location sl where sq.location_id=sl.id and  sl.usage='internal' and product_id=pp.id)) as numeric) ,3) as cc_stock_value,
                    (select ip.value_float from ir_property ip where ip.name='standard_price' AND ip.res_id=CONCAT('product.template,',pt.id) order by id desc limit 1) as standard_price
                    FROM
                        product_product pp
                    JOIN
                         product_template pt ON pt.id = pp.product_tmpl_id
                    WHERE pp.active=True AND pt.type='product'
            )""")

class stock_operation_analysis(models.Model):
    _name = 'stock.operation.analysis'
    _description = "stock Analysis"
    _auto = False

    id = fields.Integer('ID')
    date = fields.Date('Date')
    month = fields.Selection(
        [('01', 'January'), ('02', 'February'), ('03', 'March'), ('04', 'April'), ('05', 'May'), ('06', 'June'),
         ('07', 'July'), ('08', 'August'), ('09', 'September'), ('10', 'October'), ('11', 'November'),
         ('12', 'December'), ], string='Month', select=True)
    year = fields.Char('Year')
    nb_bl = fields.Integer('Number BL')
    type = fields.Selection([('incoming', 'BR'), ('internal', 'Internal'), ('outgoing', 'BL')], string='Type', select=True)
    invoice_state = fields.Selection([('invoiced', 'Invoiced'), ('none', 'None'), ('2binvoiced', '2binvoiced')], string='Invoice state', select=True)
    state = fields.Selection([('draft', 'Draft'),
                ('cancel', 'Cancelled'),
                ('waiting', 'Waiting Another Operation'),
                ('confirmed', 'Waiting Availability'),
                ('partially_available', 'Partially Available'),
                ('assigned', 'Ready to Transfer'),
                ('done', 'Transferred'),
                ], string='State', select=True)
    designation = fields.Char('Designation', readonly=True)
    over_credit = fields.Char('Over credit', readonly=True)

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'stock_operation_analysis')

        cr.execute("""
            CREATE OR REPLACE VIEW stock_operation_analysis AS (

            SELECT  min(sp.id) as id,
                    sp.create_date as date,
                    to_char(date_trunc('day',sp.create_date), 'YYYY') as year,
                    to_char(date_trunc('day',sp.create_date), 'MM') as month,
                    spt.code as type,
                    count(sp.id) as nb_bl,
                    sp.state as state,
                    sp.invoice_state as invoice_state,
                    'plafond'::character varying as over_credit,
                    'Bon'::character varying as designation
                    FROM
                        stock_picking sp
                        JOIN stock_picking_type spt ON spt.id=sp.picking_type_id
                    WHERE
                        sp.name NOT LIKE '%ret%'
                        and sp.over_credit = True
                    GROUP BY month, year, sp.create_date, spt.code, sp.state, sp.invoice_state
            UNION

            SELECT  min(sp.id) as id,
                    sp.create_date as date,
                    to_char(date_trunc('day',sp.create_date), 'YYYY') as year,
                    to_char(date_trunc('day',sp.create_date), 'MM') as month,
                    spt.code as type,
                    count(sp.id) as nb_bl,
                    sp.state as state,
                    sp.invoice_state as invoice_state,
                    'not plafond'::character varying as over_credit,
                    'Bon'::character varying as designation
                    FROM
                        stock_picking sp
                        JOIN stock_picking_type spt ON spt.id=sp.picking_type_id
                    WHERE
                        sp.name NOT LIKE '%ret%'
                        and sp.over_credit = False
                    GROUP BY month, year, sp.create_date, spt.code, sp.state, sp.invoice_state
            UNION

            SELECT  min(sp.id) as id,
                    sp.create_date as date,
                    to_char(date_trunc('day',sp.create_date), 'YYYY') as year,
                    to_char(date_trunc('day',sp.create_date), 'MM') as month,
                    spt.code as type,
                    count(sp.id) as nb_bl,
                    sp.state as state,
                    sp.invoice_state as invoice_state,
                    'plafond'::character varying as over_credit,
                    'Retour'::character varying as designation
                    FROM
                        stock_picking sp
                        JOIN stock_picking_type spt ON spt.id=sp.picking_type_id
                    WHERE
                        sp.name LIKE '%ret%'
                        and spt.code in ('outgoing', 'incoming')
                        and sp.over_credit = True
                    GROUP BY month, year, sp.create_date, spt.code, sp.state, sp.invoice_state

            UNION
            SELECT  min(sp.id) as id,
                    sp.create_date as date,
                    to_char(date_trunc('day',sp.create_date), 'YYYY') as year,
                    to_char(date_trunc('day',sp.create_date), 'MM') as month,
                    spt.code as type,
                    count(sp.id) as nb_bl,
                    sp.state as state,
                    sp.invoice_state as invoice_state,
                    'not plafond'::character varying as over_credit,
                    'Retour'::character varying as designation
                    FROM
                        stock_picking sp
                        JOIN stock_picking_type spt ON spt.id=sp.picking_type_id
                    WHERE
                        sp.name LIKE '%ret%'
                        and spt.code in ('outgoing', 'incoming')
                        and sp.over_credit = False
                    GROUP BY month, year, sp.create_date, spt.code, sp.state, sp.invoice_state
            )""")