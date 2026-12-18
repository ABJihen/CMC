from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp


class purchase_value(models.Model):
    _name = "purchase.value"
    _description = "Purchase value"
    _auto = False

    id = fields.Integer('ID')
    date = fields.Date('Date')
    cc_purchase_value = fields.Float('CC Purchase value',digits=dp.get_precision('Account'))
    eur_purchase_value = fields.Float('Purchase value EUR',digits=dp.get_precision('Account'))
    purchase_quantity = fields.Float('Purchase Quantity')
    partner_id = fields.Many2one('res.partner','Supplier')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category')
    classe_id = fields.Many2one('product.category', 'Product Classe')



    def init(self, cr):
        tools.drop_view_if_exists(cr, 'purchase_value')
        cr.execute("""
           CREATE OR REPLACE view purchase_value AS (
                SELECT
                    min(l.id) as id,
                    i.date_invoice as date,
                    l.product_id as product_id,
                    i.partner_id as partner_id,
                    (sum(l.price_subtotal) * i.rate) as cc_purchase_value,
                    (sum(l.price_subtotal)* COALESCE((select inv.rate from account_invoice inv where i.id=inv.id
                                                        and i.currency_id!=(select res_currency.id from res_currency where res_currency.name='EUR')),1) /
                                            COALESCE((SELECT res_currency_rate.rate FROM res_currency_rate,res_currency
                                                        WHERE i.currency_id!=res_currency.id and res_currency.id=res_currency_rate.currency_id and res_currency.name='EUR' AND res_currency_rate.name <= i.date_invoice
                                                        ORDER BY res_currency_rate.name desc LIMIT 1 ),1)) as eur_purchase_value,
                    sum(l.quantity) as purchase_quantity,
                    pt.categ_id as categ_id,
                    pt.classe as classe_id

                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_template pt,
                         product_product product
                    WHERE
                        l.invoice_id = i.id
                        and product.id=l.product_id
                        and pt.id=product.product_tmpl_id
                        and i.type = 'in_invoice'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        i.id, i.date_invoice,i.currency_id,i.partner_id, pt.categ_id,pt.classe, l.product_id, i.rate, l.id


               )
        """)


class purchase_value_refund(models.Model):
    _name = "purchase.value.refund"
    _description = "Purchase value refund"
    _auto = False

    id = fields.Integer('ID')
    date = fields.Date('Date')
    cc_purchase_value = fields.Float('CC Purchase value',digits=dp.get_precision('Account'))
    eur_purchase_value = fields.Float('Purchase value EUR',digits=dp.get_precision('Account'))
    purchase_quantity = fields.Float('Purchase Quantity')
    partner_id = fields.Many2one('res.partner','Supplier')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category')
    classe_id = fields.Many2one('product.category', 'Product Classe')



    def init(self, cr):
        tools.drop_view_if_exists(cr, 'purchase_value_refund')
        cr.execute("""
           CREATE OR REPLACE view purchase_value_refund AS (
                SELECT
                    min(l.id) as id,
                    i.date_invoice as date,
                    l.product_id as product_id,
                    i.partner_id as partner_id,
                    (sum(l.price_subtotal) * i.rate) as cc_purchase_value,
                    (sum(l.price_subtotal)* COALESCE((select inv.rate from account_invoice inv where i.id=inv.id
                                                        and i.currency_id!=(select res_currency.id from res_currency where res_currency.name='EUR')),1) /
                                            COALESCE((SELECT res_currency_rate.rate FROM res_currency_rate,res_currency
                                                        WHERE i.currency_id!=res_currency.id and res_currency.id=res_currency_rate.currency_id and res_currency.name='EUR' AND res_currency_rate.name <= i.date_invoice
                                                        ORDER BY res_currency_rate.name desc LIMIT 1 ),1)) as eur_purchase_value,
                    sum(l.quantity) as purchase_quantity,
                    pt.categ_id as categ_id,
                    pt.classe as classe_id

                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_template pt,
                         product_product product
                    WHERE
                        l.invoice_id = i.id
                        and product.id=l.product_id
                        and pt.id=product.product_tmpl_id
                        and i.type = 'in_refund'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        i.id, i.date_invoice,i.currency_id,i.partner_id, pt.categ_id,pt.classe, l.product_id, i.rate, l.id


               )
        """)


class follow_purchase(models.Model):
    _name = "follow.purchase"
    _description = "Follow Purchase"
    _auto = False

    id = fields.Integer('ID')
    date_due = fields.Date('Date Due')
    date_picking = fields.Date('Date Reception')
    date_order = fields.Date('Date Order')
    date_notice_reception = fields.Date('Date notice reception')
    date_notice_clearance = fields.Date('Note notice clearance')
    date_transfer_file_transit_service = fields.Date('Date transfer of the file to the transit service')
    object = fields.Char('Object')
    name = fields.Char('Name')
    minimum_planned_date = fields.Date('Date planned')
    purchase_type = fields.Selection([
            (1, _('Exploitation')),
            (2, _('Insured')),
            (3, _('Transport')),
            (4, _('Various Consumption'))
            ], 'Type')
    partner_id = fields.Many2one('res.partner', 'Supplier')
    contact_id = fields.Many2one(related='partner_id.user_id', string='Contact')
    supplier_invoice_number = fields.Char('Reference invoice')
    currency_value = fields.Float('Value Currency')
    currency_id = fields.Many2one('res.currency', 'Currency')
    payment_term = fields.Many2one('account.payment.term', 'Payment Term')
    date_payment = fields.Date('Date Payment')
    global_value = fields.Float('Global Value currency company',digits=dp.get_precision('Account'), help='value invoice company currecy + charge transit + charge financial + charge procurement + value transport + value insurance')
    procurement_charges = fields.Float(string='Procurement charges', digits=dp.get_precision('Account'))
    financial_charges = fields.Float(string='Financial charges', digits=dp.get_precision('Account'))
    transit_charges_previsionnel = fields.Float('Transit charges previsionnel', required=True)


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'follow_purchase')
        cr.execute("""
           CREATE OR REPLACE view follow_purchase AS (
                SELECT
                    i.id as id,
                    (select date_order from purchase_order where name = i.origin) as date_order,
                    (select name from purchase_order where name = i.origin) as name,
                    (select minimum_planned_date from purchase_order where name = i.origin) as minimum_planned_date,
                    (select purchase_type from purchase_order where name = i.origin) as purchase_type,
                    (select date_notice_reception from purchase_order where name = i.origin) as date_notice_reception,
                    (select date_notice_clearance from purchase_order where name = i.origin) as date_notice_clearance,
                    (select date_transfer_file_transit_service from purchase_order where name = i.origin) as date_transfer_file_transit_service,
                    (select array_to_string(array(select o.name from purchase_order p, purchase_object o, purchase_order_object_rel r
                                                  where r.object_id = o.id and r.order_id = p.id and p.name = i.origin),', ')) as object,
                    i.partner_id as partner_id,
                    i.supplier_invoice_number as supplier_invoice_number,
                    i.amount_total as currency_value,
                    i.currency_id as currency_id,
                    i.date_due as date_due,
                    i.payment_term as payment_term,
                    i.procurement_charges as procurement_charges,
                    i.financial_charges as financial_charges,                    
                    (select d.transit_charges_previsionnel from declaration d where  i.declaration_id = d.id ) as transit_charges_previsionnel,                    
                    (select r.create_date from account_move_line l, account_move_reconcile r
                                   where i.move_id = l.move_id and l.reconcile_id = r.id and i.state = 'paid'
                                   order by r.create_date DESC FETCH FIRST 1 ROWS ONLY) as date_payment,
                    (COALESCE(i.cc_amount_total,0) + COALESCE((select sum (amount_total) from purchase_order where origin = i.supplier_invoice_number and purchase_type = 2),0)
                                       + COALESCE((select sum (amount_total) from purchase_order where origin = i.supplier_invoice_number and purchase_type = 3),0)
                                       + COALESCE(i.procurement_charges,0) + COALESCE(i.financial_charges,0)
                                       + COALESCE((select transit_charges_previsionnel from declaration where id = i.declaration_id),0)) as global_value,
                    (select date_done from stock_picking where invoice_id = i.id order by date_done DESC FETCH FIRST 1 ROWS ONLY) as date_picking

                    FROM
                         account_invoice i
                    WHERE
                        i.type = 'in_invoice'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        i.id,i.partner_id,i.supplier_invoice_number,i.amount_total,i.currency_id,i.date_due,i.payment_term

               )
        """)

PURCHASE_TYPE_SELECTION = [
            (1, _('Exploitation')),
            (2, _('Insured')),
            (3, _('Transport')),
            (4, _('Various Consumption'))
            ]

class report_purchase_tracking(models.Model):
    _name = "report.purchase.tracking"
    _description = "Purchase tracking"
    _auto = False



    id = fields.Integer('ID')
    invoice_id=fields.Many2one('account.invoice','Invoice')
    date_invoice = fields.Date('Date Invoice')
    partner_id = fields.Many2one('res.partner','Supplier')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category')
    classe_id = fields.Many2one('product.category', 'Product Classe')
    purchase_quantity = fields.Float('Purchase Quantity')
    supplier_contact = fields.Many2one('res.partner','Supplier contact')
    purchase_type = fields.Selection(PURCHASE_TYPE_SELECTION,string='Purchase Type')
    price_unit = fields.Float('Price unit',digits=dp.get_precision('Account'))
    currency_id=fields.Many2one('res.currency','Currency')
    cc_price_unit = fields.Float(' CC Price unit',digits=dp.get_precision('Account'))
    invoice_cost_price = fields.Float('Cost Price unit',digits=dp.get_precision('Account'))
    sale_price = fields.Float('Sale price',digits=dp.get_precision('Account'))
    purchase_value = fields.Float('Purchase value',digits=dp.get_precision('Account'))
    cc_purchase_value = fields.Float('CC Purchase value',digits=dp.get_precision('Account'))


    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_purchase_tracking')
        cr.execute("""
           CREATE OR REPLACE view report_purchase_tracking AS (
                SELECT
                    l.id as id,
                    l.invoice_id as invoice_id,
                    i.date_invoice as date_invoice,
                    i.partner_id as partner_id,
                    l.product_id as product_id,
                    pt.classe as classe_id,
                    pt.categ_id as categ_id,
                    l.quantity as purchase_quantity,
                    res.user_id as supplier_contact,
                    purchase_order.purchase_type as purchase_type,
                    l.price_unit as price_unit,
                    i.currency_id as currency_id,
                    (l.price_unit * i.rate) as cc_price_unit,
                    l.prix_revient_unitaire as invoice_cost_price,
                    pt.currency_list_price as sale_price,
                    l.price_subtotal as purchase_value,
                    (l.price_subtotal * i.rate) as cc_purchase_value
                FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_template pt,
                         product_product product,
                         res_partner res,
                         purchase_order,
                         purchase_order_line pol
                WHERE
                        l.invoice_id = i.id
                        and product.id=l.product_id
                        and i.partner_id=res.id
                        and pt.id=product.product_tmpl_id
                        and i.type = 'in_invoice'
                        and i.state not in ('draft', 'cancel')
                        and l.purchase_line_id=pol.id
                        and pol.order_id=purchase_order.id



               )
        """)
