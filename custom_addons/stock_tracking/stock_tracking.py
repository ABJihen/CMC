# -*- coding: utf-8 -*-
from __future__ import division
from openerp import models, tools, fields, api, _
from datetime import date
from dateutil.relativedelta import relativedelta


class product_product(models.Model):
    _inherit = "product.product"

    @api.one
    def _compute_confirmed_client_instance(self):
        qty = 0
        # domain=[('picking_id','ilike','Instance'),('state','!=','cancel'),('picking_id.state','!=','cancel'),
        #         ('picking_id.picking_type_code','=','outgoing'),('product_id','=',self.id)]
        # stock_moves = self.env['stock.move'].search(domain)
        #
        # if stock_moves:
        #     for stock_move in stock_moves:
        #         if stock_move.instance_processing_state == 'confirmed':
        #             qty += stock_move.product_qty

        self.confirmed_client_instance = qty

    @api.one
    def _compute_confirmed_supplier_order(self):
        self._cr.execute('''SELECT sum(p.product_qty)
                    FROM
                        purchase_order po, purchase_order_line p                   
                    WHERE
                        po.closed_partial = False AND
                        po.id = p.order_id AND po.state in ('confirmed','approved') AND
                        p.product_id = %s AND po.date_order >= %s and po.shipped = False''', (self.id,(date(date.today().year -1 , date.today().month, 1))))

        self.confirmed_supplier_order = self._cr.fetchone()[0]

    @api.one
    def _compute_qty_expected(self):
        self.qty_expected = self.qty_available - self.confirmed_client_instance + self.confirmed_supplier_order

    @api.one
    def _compute_qty_sold_n(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.qty_sold_n = st.qty_s_n - st.qty_a_n

    @api.one
    def _compute_nbr_sales_n(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.nbr_sales_n = st.nbr_sales_n

    @api.one
    def _compute_nbr_customers_n(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.nbr_customers_n = st.nbr_customers_n

    @api.one
    def _compute_qty_purchased_n(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.qty_purchased_n = st.qty_p_n - st.qty_pa_n

    # @api.one
    # def _compute_qty_net_internal_consumption_n(self):
    #     self.qty_net_internal_consumption_n = None

    @api.one
    def _compute_qty_sold_n_1(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.qty_sold_n_1 = st.qty_s_n_1 - st.qty_a_n_1

    @api.one
    def _compute_nbr_sales_n_1(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.nbr_sales_n_1 = st.nbr_sales_n_1

    @api.one
    def _compute_nbr_customers_n_1(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.nbr_customers_n_1 = st.nbr_customers_n_1

    @api.one
    def _compute_qty_purchased_n_1(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.qty_purchased_n_1 = st.qty_p_n_1 - st.qty_pa_n_1

    # @api.one
    # def _compute_qty_net_internal_consumption_n_1(self):
    #     self.qty_net_internal_consumption_n_1 = None

    @api.one
    def _compute_qty_stock_eoy_n_1(self):
        self.qty_stock_eoy_n_1 = None

    # @api.one
    # def _compute_qty_stock_min(self):
    #     self.qty_stock_min = (self.qty_sold_n_1*self.replenishment_times_required)/360

    @api.one
    def _compute_reference_supplier(self):
        ref = None
        if self.seller_ids:
            for seller in self.seller_ids:
                ref = seller.name.id
                break

        self.reference_supplier = ref

    @api.one
    def _compute_nbr_order_year(self):
        st = self.env['res.partner'].search([('id', '=', self.seller_id.id)])
        self.nbr_order_year = st.nbr_orders_year

    # @api.one
    # def _compute_replenishment_times_required(self):
    #     ref = None
    #     if self.seller_ids:
    #         for seller in self.seller_ids:
    #             ref = seller.delay
    #             break
    #     self.replenishment_times_required = ref

    # @api.one
    # def _compute_date_order_triggered(self):
    #     self.date_order_triggered = None

    @api.one
    def _compute_qty_monthly_sold(self):
        st = self.env['report.stock.tracking'].search([('product_id', '=', self.id)])
        self.qty_monthly_sold = st.qty_v_12 / 12

    @api.one
    def _compute_stock_min_nbr_year(self):
        if self.nbr_order_year > 0:
            self.stock_min_nbr_year = 12 / self.nbr_order_year

    @api.one
    def _compute_stock_min_qty(self):
        self.stock_min_qty = self.qty_monthly_sold * self.stock_min_nbr_year

    @api.one
    def _compute_order_qty(self):
        self.order_qty = self.stock_min_qty - self.qty_available

    @api.one
    def _compute_order_value(self):
        self.order_value = self.order_qty * self.standard_price

    @api.one
    def compute_customer_nbr_n_1(self):
        if self.nbr_customers_n_1 < 5:
            self.customer_nbr_n_1_n = self.nbr_customers_n_1
        elif self.nbr_customers_n_1 >= 5:
            self.customer_nbr_n_1_n = ('+5')

        return (self.customer_nbr_n_1_n)

    @api.one
    def compute_nbr_month_rotation_stock(self):
        if self.qty_monthly_sold != 0:
            self.nbr_month_rotation_stock = self.qty_available / self.qty_monthly_sold

    @api.one
    def _get_order_state(self):
        self.order_state = _('untreated')
        purchase_lines = self.env['purchase.order.line'].search(
            [('product_id', '=', self.id), ('order_id.state', '=', 'confirmed')])
        if purchase_lines:
            self.order_state = _('Commanded')


    confirmed_client_instance = fields.Float(string='Confirmed client instance',
                                             compute='_compute_confirmed_client_instance', store=False)
    confirmed_supplier_order = fields.Float(string='Confirmed supplier order',
                                            compute='_compute_confirmed_supplier_order', store=False)
    qty_expected = fields.Float(string='Quantity expected', compute='_compute_qty_expected', store=False)
    qty_sold_n = fields.Float(string='Quantity sold N', compute='_compute_qty_sold_n', store=False,
                              help="it is the amount of quantity sold in the current year")
    nbr_sales_n = fields.Float(string='Number of sales N', compute='_compute_nbr_sales_n', store=False,
                               help="it's the number of sales in the current year")
    nbr_customers_n = fields.Float(string='Number of customers N', compute='_compute_nbr_customers_n', store=False,
                                   help="it's the number of customers in the current year")
    qty_purchased_n = fields.Float(string='Quantity purchased N', compute='_compute_qty_purchased_n', store=False,
                                   help="it's the sum of the quantity purchased last year")
    # qty_net_internal_consumption_n = fields.Float(string='Quantity net internal consumption N', compute='_compute_qty_net_internal_consumption_n', store=False)
    qty_sold_n_1 = fields.Float(string='Quantity sold N-1', compute='_compute_qty_sold_n_1', store=False,
                                help="it is the amount of quantity sold in the last year")
    nbr_sales_n_1 = fields.Float(string='Number of sales N-1', compute='_compute_nbr_sales_n_1', store=False,
                                 help="that's the number of sales in the last year")
    nbr_customers_n_1 = fields.Float(string='Number of customers N-1', compute='_compute_nbr_customers_n_1',
                                     store=False, help="that's the number of customers in the last year")
    qty_purchased_n_1 = fields.Float(string='Quantity purchased N-1', compute='_compute_qty_purchased_n_1', store=False,
                                     help="it is the sum of the quantity purchased the current year")
    # qty_net_internal_consumption_n_1 = fields.Float(string='Quantity net internal consumption N-1', compute='_compute_qty_net_internal_consumption_n_1', store=False)
    qty_stock_eoy_n_1 = fields.Float(string='Stock at 31/12/N-1', compute='_compute_qty_stock_eoy_n_1', store=False)
    # qty_stock_min = fields.Float(string='Stock Minimum', compute='_compute_qty_stock_min', store=False)
    reference_supplier = fields.Many2one('res.partner', string='Reference supplier',
                                         compute='_compute_reference_supplier', store=False)
    # replenishment_times_required = fields.Float(string='Replenishment times required', compute='_compute_replenishment_times_required', store=False)
    # date_order_triggered = fields.Datetime(string='Date the order was triggered', compute='_compute_date_order_triggered', store=False)
    qty_monthly_sold = fields.Float(string='Quantity monthly sold', compute='_compute_qty_monthly_sold', store=False,
                                    help="Quantity monthly sold = Quantity sold N-1 /12")
    stock_min_qty = fields.Float(string='Stock Minimum of Quantity', compute='_compute_stock_min_qty', store=False,
                                 help="Stock Minimum of Quantity = Quantity monthly sold * Minimum stock in number of months")
    order_qty = fields.Float(string='To Order in Quantity', compute='_compute_order_qty', store=False,
                             help="To Order in Quantity = Stock Minimum of Quantity - Quantity in stock")
    order_value = fields.Float(string='To Order in Value', compute='_compute_order_value', store=False,
                               help="To Order in Value = To Order in Quantity * Cost")
    nbr_order_year = fields.Float(string='number of orders / years', compute='_compute_nbr_order_year', store=False)
    stock_min_nbr_year = fields.Float(string='Minimum stock in number of months', compute='_compute_stock_min_nbr_year',
                                      store=False,
                                      help="Minimum stock in number of months = 12 / number of orders per years")
    customer_nbr_n_1_n = fields.Char(compute='compute_customer_nbr_n_1', store=False,
                                     string='number of customer (N-1) +5',
                                     help="Number of customer (N-1) =  Number of customers N-1 if < 5 and +5 if Number of customers N-1 >=5")
    nbr_month_rotation_stock = fields.Float(compute="compute_nbr_month_rotation_stock", store=False,
                                            string="Number of months of rotation in stock",
                                            help="Number of months of rotation in stock = qty_available/ Quantity monthly sold ")
    order_state = fields.Char(string='Order state', compute='_get_order_state', default="untreated")


class report_stock_tracking(models.Model):
    _name = "report.stock.tracking"
    _description = "Report Stock tracking"
    _auto = False

    @api.one
    @api.depends('stock_min_qty', 'qty_available')
    def _get_is_min_limit_available(self):
        self.is_min_limit_available = self.stock_min_qty > self.qty_available

    id = fields.Integer('id', readonly=True)
    product_id = fields.Many2one('product.product', 'Product', readonly=True)
    qty_s_n = fields.Float(string='Quantity sold N', )
    qty_a_n = fields.Float(string='Quantity sold N', )
    nbr_sales_n = fields.Float(string='Number of sales N', )
    nbr_customers_n = fields.Float(string='Number of customers N', )
    qty_p_n = fields.Float(string='Quantity purchased N', )
    qty_pa_n = fields.Float(string='Quantity purchased N', )
    qty_s_n_1 = fields.Float(string='Quantity sold N-1', )
    qty_a_n_1 = fields.Float(string='Quantity sold N-1', )
    nbr_sales_n_1 = fields.Float(string='Number of sales N-1', )
    nbr_customers_n_1 = fields.Float(string='Number of customers N-1', )
    qty_p_n_1 = fields.Float(string='Quantity purchased N-1', )
    qty_pa_n_1 = fields.Float(string='Quantity purchased N-1', )
    qty_v_12 = fields.Float(string='Quantity sold last 12 month', )
    qty_monthly_sold = fields.Float(string='Quantity monthly sold', )
    stock_min_nbr_year = fields.Float(string='Minimum stock in number of months')
    stock_min_qty = fields.Float(string='Quantity stock minimum')
    default_code = fields.Char(related='product_id.default_code', string='Internal Reference')
    name_template = fields.Char(related='product_id.name_template', string='name')
    uom_id = fields.Many2one('product.uom', 'Unit of Measure')
    classe = fields.Many2one(related='product_id.classe', string="Class")
    categ_id = fields.Many2one(related='product_id.categ_id', string='Internal Category', required=True)
    qty_available = fields.Float(related='product_id.qty_available', string='Qty Stock')
    # confirmed_client_instance = fields.Float(related='product_id.confirmed_client_instance',string='Confirmed client instance',  store=False)
    confirmed_supplier_order = fields.Float(related='product_id.confirmed_supplier_order',
                                            string='Confirmed supplier order', store=False)
    qty_expected = fields.Float(related='product_id.confirmed_supplier_order', string='Quantity expected', store=False)
    currency_list_price = fields.Float(related='product_id.currency_list_price', string='Sale Price')
    standard_price = fields.Float(related='product_id.standard_price', String='Standard price')
    purchase_cost_price = fields.Float(string='Purchase Cost Price', related='product_id.purchase_cost_price',
                                       store=False)
    last_purchase_price = fields.Float(related='product_id.last_purchase_price', string="Last purchase price")
    qty_sold_n = fields.Float(related='product_id.qty_sold_n', string='Quantity sold N')
    qty_purchased_n = fields.Float(related='product_id.qty_purchased_n', string='Quantity purchased N')
    # qty_net_internal_consumption_n = fields.Float(related='product_id.qty_net_internal_consumption_n', string='Quantity net internal consumption N')
    qty_sold_n_1 = fields.Float(related='product_id.qty_sold_n_1', string='Quantity sold N-1')
    qty_purchased_n_1 = fields.Float(related='product_id.qty_purchased_n_1', string='Quantity purchased N-1')
    # qty_net_internal_consumption_n_1 = fields.Float(related='product_id.qty_net_internal_consumption_n_1', string='Quantity net internal consumption N')
    qty_stock_eoy_n_1 = fields.Float(related='product_id.qty_stock_eoy_n_1', string='Stock at 31/12/N-1')
    # qty_stock_min = fields.Float(related='product_id.qty_stock_eoy_n_1', string='Stock Minimum')
    reference_supplier = fields.Char(string='Reference supplier')
    # replenishment_times_required = fields.Float(string='Replenishment times required')
    # date_order_triggered = fields.Datetime(related='product_id.date_order_triggered', string='Date the order was triggered')
    nbr_orders_year = fields.Integer(string='Number of orders / year')
    order_qty = fields.Float(related='product_id.order_qty', string='To Order in Quantity', )
    order_value = fields.Float(related='product_id.order_value', string='To Order in Value', )

    is_min_limit_available = fields.Boolean(compute='_get_is_min_limit_available',
                                            string="Min limit available",
                                            search='_search_is_min_limit_available', )

    @api.model
    def _search_is_min_limit_available(self, operator, operand):
        recs = self.search([]).filtered(lambda d: d.is_min_limit_available is True)
        if operator == '=' and operand:
            return [('id', 'in', recs.mapped('id'))]
        return [('id', 'not in', recs.mapped('id'))]

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_stock_tracking')
        cr.execute("""
                    CREATE OR REPLACE view report_stock_tracking AS (
                        SELECT 
                        	pp.id,
                            pp.id AS product_id,
                            psu.factor,
                            ptd.uom_id,
                            ( SELECT sum(account_invoice_line.quantity) AS qty
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >= cast((date_trunc('year', current_date)) as date) AND account_invoice_line.product_id = pp.id
                                  GROUP BY account_invoice_line.product_id) AS qty_s_n,
                            ( SELECT sum(account_invoice_line.quantity) AS qty
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_refund'::text AND account_invoice.date_invoice >= cast((date_trunc('year', current_date)) as date) AND account_invoice_line.product_id = pp.id
                                  GROUP BY account_invoice_line.product_id) AS qty_a_n,
                            ( SELECT count(DISTINCT account_invoice_line.id) AS count
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >= cast((date_trunc('year', current_date)) as date) AND account_invoice_line.product_id = pp.id) AS nbr_sales_n,
                            ( SELECT count(DISTINCT account_invoice.partner_id) AS count
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >= cast((date_trunc('year', current_date)) as date) AND account_invoice_line.product_id = pp.id) AS nbr_customers_n,
                            ( SELECT sum(li.quantity * (psu.factor / u.factor)) AS qty_p
                                   FROM account_invoice ai,
                                    account_invoice_line li,
                                    product_uom u
                                  WHERE ai.id = li.invoice_id AND u.id = li.uos_id AND (ai.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND ai.type::text = 'in_invoice'::text AND ai.date_invoice >= cast((date_trunc('year', current_date)) as date) AND li.product_id = pp.id
                                  GROUP BY li.product_id) AS qty_p_n,
                            ( SELECT sum(li.quantity * (psu.factor / u.factor)) AS qty_p
                                   FROM account_invoice ai,
                                    account_invoice_line li,
                                    product_uom u
                                  WHERE ai.id = li.invoice_id AND u.id = li.uos_id AND (ai.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND ai.type::text = 'in_refund'::text AND ai.date_invoice >= cast((date_trunc('year', current_date)) as date) AND li.product_id = pp.id
                                  GROUP BY li.product_id) AS qty_pa_n,
                            ( SELECT sum(account_invoice_line.quantity) AS qty_n
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >= cast(date_trunc('year', current_date - INTERVAL '12 months') as date) AND account_invoice.date_invoice <= cast((date_trunc('year', current_date - INTERVAL '12 months') + INTERVAL '12 months - 1 day')as date) AND account_invoice_line.product_id = pp.id
                                  GROUP BY account_invoice_line.product_id) AS qty_s_n_1,
                            ( SELECT sum(account_invoice_line.quantity) AS qty_n
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_refund'::text AND account_invoice.date_invoice >= cast(date_trunc('year', current_date - INTERVAL '12 months') as date) AND account_invoice.date_invoice <= cast((date_trunc('year', current_date - INTERVAL '12 months') + INTERVAL '12 months - 1 day')as date) AND account_invoice_line.product_id = pp.id
                                  GROUP BY account_invoice_line.product_id) AS qty_a_n_1,
                            ( SELECT count(DISTINCT account_invoice_line.id) AS count
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >= cast(date_trunc('year', current_date - INTERVAL '12 months') as date) AND account_invoice.date_invoice <= cast((date_trunc('year', current_date - INTERVAL '12 months') + INTERVAL '12 months - 1 day')as date) AND account_invoice_line.product_id = pp.id) AS nbr_sales_n_1,
                            ( SELECT count(DISTINCT account_invoice.partner_id) AS count
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >= cast(date_trunc('year', current_date - INTERVAL '12 months') as date) AND account_invoice.date_invoice <= cast((date_trunc('year', current_date - INTERVAL '12 months') + INTERVAL '12 months - 1 day')as date) AND account_invoice_line.product_id = pp.id) AS nbr_customers_n_1,
                            ( SELECT sum(li.quantity * (psu.factor / u.factor)) AS qty_pn
                                   FROM account_invoice ai,
                                    account_invoice_line li,
                                    product_uom u
                                  WHERE ai.id = li.invoice_id AND u.id = li.uos_id AND (ai.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND ai.type::text = 'in_invoice'::text AND ai.date_invoice >= cast(date_trunc('year', current_date - INTERVAL '12 months') as date) AND ai.date_invoice <= cast((date_trunc('year', current_date - INTERVAL '12 months') + INTERVAL '12 months - 1 day')as date) AND li.product_id = pp.id
                                  GROUP BY li.product_id) AS qty_p_n_1,
                            ( SELECT sum(li.quantity * (psu.factor / u.factor)) AS qty_
                                   FROM account_invoice ai,
                                    account_invoice_line li,
                                    product_uom u
                                  WHERE ai.id = li.invoice_id AND u.id = li.uos_id AND (ai.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND ai.type::text = 'in_refund'::text AND ai.date_invoice >= cast(date_trunc('year', current_date - INTERVAL '12 months') as date) AND ai.date_invoice <= cast((date_trunc('year', current_date - INTERVAL '12 months') + INTERVAL '12 months - 1 day')as date) AND li.product_id = pp.id
                                  GROUP BY li.product_id) AS qty_pa_n_1,
                            ( SELECT sum(account_invoice_line.quantity) AS qty_v_n
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >=  cast(date_trunc('month', current_date - INTERVAL '12 months') as date) AND account_invoice.date_invoice < cast(date_trunc('month', current_date) as date) AND account_invoice_line.product_id = pp.id
                                  GROUP BY account_invoice_line.product_id) AS qty_v_12,
                            (( SELECT sum(account_invoice_line.quantity) AS qty_v_n
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >=  cast(date_trunc('month', current_date - INTERVAL '12 months') as date) AND account_invoice.date_invoice < cast(date_trunc('month', current_date) as date) AND account_invoice_line.product_id = pp.id
                                  GROUP BY account_invoice_line.product_id)) / 12::numeric AS qty_monthly_sold,
                            ( SELECT COALESCE(12 / NULLIF(partner.nbr_orders_year, 0), 0) AS "coalesce"
                                   FROM res_partner partner,
                                    product_supplierinfo ps
                                  WHERE ps.name = partner.id AND pp.product_tmpl_id = ps.product_tmpl_id
                                 LIMIT 1) AS stock_min_nbr_year,
                            (( SELECT sum(account_invoice_line.quantity) AS qty_v_n
                                   FROM account_invoice,
                                    account_invoice_line
                                  WHERE account_invoice.id = account_invoice_line.invoice_id AND (account_invoice.state::text = ANY (ARRAY['open'::character varying, 'paid'::character varying]::text[])) AND account_invoice.type::text = 'out_invoice'::text AND account_invoice.date_invoice >=  cast(date_trunc('month', current_date - INTERVAL '12 months') as date) AND account_invoice.date_invoice < cast(date_trunc('month', current_date) as date) AND account_invoice_line.product_id = pp.id
                                  GROUP BY account_invoice_line.product_id)) / 12::numeric * (( SELECT COALESCE(12 / NULLIF(partner.nbr_orders_year, 0), 0) AS "coalesce"
                                   FROM res_partner partner,
                                    product_supplierinfo ps
                                  WHERE ps.name = partner.id AND pp.product_tmpl_id = ps.product_tmpl_id
                                 LIMIT 1))::numeric AS stock_min_qty,
                            ( SELECT partner.name
                                   FROM res_partner partner,
                                    product_supplierinfo ps
                                  WHERE ps.name = partner.id AND pp.product_tmpl_id = ps.product_tmpl_id
                                 LIMIT 1) AS reference_supplier,
                            ( SELECT ps.delay
                                   FROM product_supplierinfo ps
                                  WHERE pp.product_tmpl_id = ps.product_tmpl_id
                                 LIMIT 1) AS replenishment_times_required,
                            ( SELECT partner.nbr_orders_year
                                   FROM res_partner partner,
                                    product_supplierinfo ps
                                  WHERE ps.name = partner.id AND pp.product_tmpl_id = ps.product_tmpl_id
                                 LIMIT 1) AS nbr_orders_year
                           FROM product_product pp,
                            product_template ptd,
                            product_uom psu
                          WHERE pp.active = true AND pp.product_tmpl_id = ptd.id AND ptd.uom_id = psu.id
                          GROUP BY pp.id, psu.factor, ptd.uom_id
                       )
                """)


class product_sale_lower(models.Model):
    _name = "product.sale.lower"
    _description = "Product Sale Lower"
    _auto = False

    @api.one
    def calc_lower_rate(self):
        if self.quarter_sale != 0:
            self.lower_rate = ((self.moy_yearly_sale - self.quarter_sale) / self.quarter_sale)

    id = fields.Integer('id', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Partner')
    product_id = fields.Many2one('product.product', string='Product')
    categ_id = fields.Many2one('product.category', 'Product Category', readonly=True)
    product_classe_id = fields.Many2one('product.category', 'Classe', readonly=True)
    currency_list_price = fields.Float(string='Sale Price')

    salesman_id = fields.Many2one('res.partner', 'Salesman')
    quarter_sale = fields.Float('current sale quarter ')

    moy_yearly_sale = fields.Float('yearly sale average')
    lower_rate = fields.Float('lower rate', compute='calc_lower_rate')

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'product_sale_lower')

        date_12_m_ago = (date(date.today().year, date.today().month, 1)) + relativedelta(months=-15)
        date_3_m_ago =  (date(date.today().year, date.today().month, 1)) + relativedelta(months=-4)
        date_1_m_ago = (date(date.today().year, date.today().month, 1))

        cr.execute("""
                    CREATE OR REPLACE view product_sale_lower AS (
                    SELECT min(ps.id) as id, ps.partner_id, ps.product_id, ps.categ_id, ps.product_classe_id, ps.currency_list_price, ps.salesman_id,
                    sum(ps.quarter_sale) as quarter_sale, sum(ps.moy_yearly_sale) as moy_yearly_sale FROM
                           (  
                                    SELECT
                                        min(l.id) as id,
                                        l.partner_id as partner_id,
                                        l.product_id as product_id,
                                        pt.categ_id as categ_id,
                                        pt.classe as product_classe_id,
                                        pt.currency_list_price as currency_list_price,
                                        (SELECT pr.salesman_id FROM partner_categ_rel pr WHERE pr.partner_id=l.partner_id
                                        AND pr.categ_id = pt.classe limit 1) as salesman_id,
                                        sum (l.quantity) as quarter_sale,

                                        (select (sum(ll.quantity))/4 from account_invoice_line ll, account_invoice il 
                                        where il.id = ll.invoice_id and il.state in ('open', 'paid')
                                        and il.type in ('out_invoice')                                                               
                                        and il.date_invoice >= %s and il.date_invoice < %s 
                                        and ll.product_id = l.product_id and l.partner_id = ll.partner_id 
                                        group by ll.product_id) as moy_yearly_sale

                                    FROM
                                        account_invoice_line l,
                                        product_template pt, 
                                        product_category pc,
                                        product_product product,
                                        account_invoice i          

                                    WHERE
                                        i.id = l.invoice_id and i.state in ('open', 'paid')
                                        and pt.id=product.product_tmpl_id 
                                        and pc.id=pt.categ_id
                                        and product.id=l.product_id
                                        and i.type in ('out_invoice')                                                               
                                        and i.date_invoice >= %s and i.date_invoice < %s

                                    GROUP BY
                                        l.partner_id,l.product_id,pt.categ_id,pt.classe,pt.currency_list_price
                                
                            UNION
                                
                                    SELECT
                                        min(l.id) as id,
                                        l.partner_id as partner_id,
                                        l.product_id as product_id,
                                        pt.categ_id as categ_id,
                                        pt.classe as product_classe_id,
                                        pt.currency_list_price as currency_list_price,
                                        (SELECT pr.salesman_id FROM partner_categ_rel pr WHERE pr.partner_id=l.partner_id
                                        AND pr.categ_id = pt.classe limit 1) as salesman_id,
                                        (sum(l.quantity)) * -1 as quarter_sale,
    
                                        (select (sum(ll.quantity))/-4 from account_invoice_line ll, account_invoice il 
                                            where il.id = ll.invoice_id and il.state in ('open', 'paid')
                                            and il.type in ('out_refund')                                                               
                                            and il.date_invoice >= %s and il.date_invoice < %s 
                                            and ll.product_id = l.product_id and l.partner_id = ll.partner_id 
                                            group by ll.product_id ) as moy_yearly_sale                                
    
                                    FROM
                                        account_invoice_line l,
                                        product_template pt, 
                                        product_product product,
                                        account_invoice i
    
                                    WHERE
                                        i.id = l.invoice_id and i.state in ('open', 'paid')
                                        and pt.id=product.product_tmpl_id 
                                        and product.id=l.product_id
                                        and i.type in ('out_refund')
                                        and i.date_invoice >= %s and i.date_invoice < %s
    
                                    GROUP BY
                                        l.partner_id,l.product_id,pt.categ_id,pt.classe,pt.currency_list_price
                            ) as ps
                             WHERE quarter_sale < moy_yearly_sale
                             group by  ps.partner_id, ps.product_id, ps.categ_id, ps.product_classe_id, ps.currency_list_price, ps.salesman_id

                       )
                    """, ( date_12_m_ago, date_3_m_ago, date_3_m_ago, date_1_m_ago,
                           date_12_m_ago, date_3_m_ago, date_3_m_ago, date_1_m_ago,

        ))


class product_non_sold(models.Model):
    _name = "product.non.sold"
    _description = "Product Non Sold"
    _auto = False

    id = fields.Integer('id', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Partner')
    product_id = fields.Many2one('product.product', string='Product')
    categ_id = fields.Many2one('product.category', 'Product Category', readonly=True)
    product_classe_id = fields.Many2one('product.category', 'Classe', readonly=True)
    currency_list_price = fields.Float(string='Sale Price')
    currency_list_price=fields.Float(string='List price')
    salesman_id = fields.Many2one('res.partner', 'Salesman')
    quarter_sale = fields.Float('current sale quarter ')
    moy_yearly_sale = fields.Float('yearly sale average')

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'product_non_sold')
        date_12_m_ago = (date(date.today().year, date.today().month, 1)) + relativedelta(months=-15)
        date_3_m_ago =  (date(date.today().year, date.today().month, 1)) + relativedelta(months=-4)
        date_1_m_ago = (date(date.today().year, date.today().month, 1))

        cr.execute("""
                            CREATE OR REPLACE view product_non_sold AS (
                            SELECT min(ps.id) as id, ps.partner_id, ps.product_id, ps.categ_id, ps.product_classe_id, ps.currency_list_price, ps.salesman_id,
                                    sum(ps.moy_yearly_sale) as moy_yearly_sale, sum(ps.quarter_sale) as quarter_sale FROM
                                   (  
                                            SELECT
                                                min(l.id) as id,
                                                l.partner_id as partner_id,
                                                l.product_id as product_id,
                                                pt.categ_id as categ_id,
                                                pt.classe as product_classe_id,
                                                pt.currency_list_price as currency_list_price,
                                                (SELECT pr.salesman_id FROM partner_categ_rel pr WHERE pr.partner_id=l.partner_id
                                                    AND pr.categ_id = pt.classe limit 1) as salesman_id,
                                                sum(l.quantity) /4  as moy_yearly_sale,

                                                (select (sum(ll.quantity)) from account_invoice_line ll, account_invoice il 
                                                where il.id = ll.invoice_id and il.state in ('open', 'paid')
                                                and il.type in ('out_invoice')                                                               
                                                and il.date_invoice >= %s and il.date_invoice < %s 
                                                and ll.product_id = l.product_id and l.partner_id = ll.partner_id 
                                                group by ll.product_id) as quarter_sale

                                            FROM
                                                account_invoice_line l,
                                                product_template pt, 
                                                product_category pc,
                                                product_product product,
                                                account_invoice i          

                                            WHERE
                                                i.id = l.invoice_id and i.state in ('open', 'paid')
                                                and pt.id=product.product_tmpl_id 
                                                and pc.id=pt.categ_id
                                                and product.id=l.product_id
                                                and i.type in ('out_invoice')                                                               
                                                and i.date_invoice >= %s and i.date_invoice < %s

                                            GROUP BY
                                                l.partner_id,l.product_id,pt.categ_id,pt.classe,pt.currency_list_price

                                    UNION

                                            SELECT
                                                min(l.id) as id,
                                                l.partner_id as partner_id,
                                                l.product_id as product_id,
                                                pt.categ_id as categ_id,
                                                pt.classe as product_classe_id,
                                                pt.currency_list_price as currency_list_price,
                                                (SELECT pr.salesman_id FROM partner_categ_rel pr WHERE pr.partner_id=l.partner_id
                                                    AND pr.categ_id = pt.classe limit 1) as salesman_id,
                                                (sum(l.quantity)) / -4 as moy_yearly_sale,

                                                (select (sum(ll.quantity)) from account_invoice_line ll, account_invoice il 
                                                    where il.id = ll.invoice_id and il.state in ('open', 'paid')
                                                    and il.type in ('out_refund')                                                               
                                                    and il.date_invoice >= %s and il.date_invoice < %s 
                                                    and ll.product_id = l.product_id and l.partner_id = ll.partner_id 
                                                    group by ll.product_id ) as quarter_sale                                

                                            FROM
                                                account_invoice_line l,
                                                product_template pt, 
                                                product_product product,
                                                account_invoice i

                                            WHERE
                                                i.id = l.invoice_id and i.state in ('open', 'paid')
                                                and pt.id=product.product_tmpl_id 
                                                and product.id=l.product_id
                                                and i.type in ('out_refund')
                                                and i.date_invoice >= %s and i.date_invoice < %s

                                            GROUP BY
                                                l.partner_id,l.product_id,pt.categ_id,pt.classe,pt.currency_list_price
                                    ) as ps
                                    
                                    group by  ps.partner_id, ps.product_id, ps.categ_id, ps.product_classe_id , ps.currency_list_price,ps.salesman_id
                                    
                               
                               )
                            """, ( date_3_m_ago, date_1_m_ago, date_12_m_ago, date_3_m_ago,
                                  date_3_m_ago, date_1_m_ago, date_12_m_ago, date_3_m_ago,

                ))
