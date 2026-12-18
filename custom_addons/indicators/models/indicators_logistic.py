from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp


class deliveries_tracking(models.Model):
    _name = "deliveries.tracking"
    _description = "Deliveries Tracking"
    _auto = False

    id = fields.Integer('ID')
    month = fields.Selection([('01','January'),('02','February'),('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    year = fields.Char('Year', size=4, readonly=True)
    partner_id = fields.Many2one('res.partner','Deliverer')
    nb_deliveries = fields.Integer('Deliveries Number')
    nb_customers = fields.Integer('Customers Number')
    mileage = fields.Integer('Mileage')
    value_bl = fields.Float('BL Value', digits=dp.get_precision('Account'))



    def init(self, cr):
        tools.drop_view_if_exists(cr, 'deliveries_tracking')
        cr.execute("""
           CREATE OR REPLACE view deliveries_tracking AS (
                SELECT
                    min(d.id) as id,
                    to_char(date_trunc('day',sp.date_done), 'YYYY') as year,
                    to_char(date_trunc('day',sp.date_done), 'MM') as month,
                    d.partner_id as partner_id,
                    count(distinct(pr.picking_id)) as nb_deliveries,
                    sum(((l.price_unit * sm.product_qty) * (100 - l.discount))/100) as value_bl,
                    count(distinct(sp.partner_id)) as nb_customers,
                    0 as mileage
                FROM
                    carrier_program d
                    INNER JOIN stock_picking_carrier_rel pr ON pr.carrier_program_id=d.id
                    INNER JOIN stock_picking sp ON sp.id=pr.picking_id
                    INNER JOIN stock_move sm ON sm.picking_id = pr.picking_id
                    INNER JOIN procurement_order p ON sm.procurement_id = p.id
                    INNER JOIN sale_order_line l ON  p.sale_line_id = l.id

                GROUP BY month,year,d.partner_id


               )
        """)

class deliveries_tracking_recap(models.Model):
    _name = "deliveries.tracking.recap"
    _description = "Deliveries Tracking Recap"
    _auto = False

    id = fields.Integer('ID')
    month = fields.Selection(
        [('01', 'January'), ('02', 'February'), ('03', 'March'), ('04', 'April'), ('05', 'May'), ('06', 'June'),
         ('07', 'July'), ('08', 'August'), ('09', 'September'), ('10', 'October'), ('11', 'November'),
         ('12', 'December'), ], string='Month', readonly=True, select=True)
    year = fields.Char('Year', size=4, readonly=True)
    nb_bl = fields.Integer('Number BL')
    nb_customers = fields.Integer('Customers Number')
    value_bl = fields.Float('BL Value', digits=dp.get_precision('Account'))
    type_program = fields.Selection([('Counter', 'Counter'), ('quick_post', 'Quick post'), ('louage', 'Louage'), ('delivery', 'Delivery')], string='Type program')
    mileage = fields.Integer('Mileage')


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'deliveries_tracking_recap')
        cr.execute("""
           CREATE OR REPLACE view deliveries_tracking_recap AS (
               SELECT
                    min(sp.id) as id,
                    to_char(date_trunc('day',sp.date_done), 'YYYY') as year,
                    to_char(date_trunc('day',sp.date_done), 'MM') as month,
                    sum(((l.price_unit * sm.product_qty) * (100 - l.discount))/100) as value_bl,
                    count(distinct(sp.id)) as nb_bl,
                    count(distinct(sp.partner_id)) as nb_customers,
                    d.type_program as type_program,
                    0 as mileage
                FROM
                    stock_picking sp
                    LEFT JOIN stock_picking_carrier_rel pr ON sp.id=pr.picking_id
                    LEFT JOIN carrier_program d ON pr.carrier_program_id=d.id
                    JOIN stock_picking_type spt ON spt.id=sp.picking_type_id
                    JOIN res_partner rp ON rp.id=sp.partner_id
                    JOIN stock_move sm ON sm.picking_id = sp.id
                    JOIN procurement_order p ON sm.procurement_id = p.id
                    JOIN sale_order_line l ON  p.sale_line_id = l.id

                WHERE
                    sp.state='done'
                    and spt.code='outgoing'
                    and sp.name NOT LIKE '%ret%'
                GROUP BY month,year,type_program,mileage
               )
        """)