from openerp import models, tools, fields, api, _

from datetime import datetime
import openerp.addons.decimal_precision as dp

class sale_value(models.Model):
    _name = "sale.value"
    _description = "sale value"
    _auto = False

    id = fields.Integer('ID')
    date = fields.Date('Date')
    cc_sale_value = fields.Float('CC sale value',digits=dp.get_precision('Account'))
    eur_sale_value = fields.Float('Sale value EUR',digits=dp.get_precision('Account'))
    sale_quantity = fields.Float('Sale Quantity')
    partner_id = fields.Many2one('res.partner','Customer')
    sector_id = fields.Many2one(comodel_name='res.partner.sector', string='Sector')
    area_id= fields.Many2one('res.partner.area', string='Area')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category')
    classe_id = fields.Many2one('product.category', 'Product Classe')



    def init(self, cr):
        tools.drop_view_if_exists(cr, 'sale_value')
        cr.execute("""
           CREATE OR REPLACE view sale_value AS (
                SELECT
                    min(l.id) as id,
                    i.date_invoice as date,
                    l.product_id as product_id,
                    i.partner_id as partner_id,
                    rp.sector_id as sector_id,
                    rp.area_id as area_id,
                    (sum(l.price_subtotal) * i.sale_rate) as cc_sale_value,
                    (sum(l.price_subtotal)) as eur_sale_value,
                    sum(l.quantity) as sale_quantity,
                    pt.categ_id as categ_id,
                    pt.classe as classe_id

                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         res_partner rp,
                         product_template pt,
                         product_product product
                    WHERE
                        l.invoice_id = i.id
                        and i.partner_id=rp.id
                        and product.id=l.product_id
                        and pt.id=product.product_tmpl_id
                        and i.type = 'out_invoice'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        i.date_invoice, i.partner_id, rp.sector_id, rp.area_id, pt.categ_id,pt.classe, l.product_id, i.sale_rate, l.id


               )
        """)



class sale_value_refund(models.Model):
    _name = "sale.value.refund"
    _description = "sale value refund"
    _auto = False

    id = fields.Integer('ID')
    date = fields.Date('Date')
    cc_sale_value = fields.Float('CC sale value',digits=dp.get_precision('Account'))
    eur_sale_value = fields.Float('Sale value EUR',digits=dp.get_precision('Account'))
    sale_quantity = fields.Float('Sale Quantity')
    partner_id = fields.Many2one('res.partner','Customer')
    sector_id = fields.Many2one(comodel_name='res.partner.sector', string='Sector')
    area_id= fields.Many2one('res.partner.area', string='Area')
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category')
    classe_id = fields.Many2one('product.category', 'Product Classe')



    def init(self, cr):
        tools.drop_view_if_exists(cr, 'sale_value_refund')
        cr.execute("""
           CREATE OR REPLACE view sale_value_refund AS (
                SELECT
                    min(l.id) as id,
                    i.date_invoice as date,
                    l.product_id as product_id,
                    i.partner_id as partner_id,
                    rp.sector_id as sector_id,
                    rp.area_id as area_id,
                    (sum(l.price_subtotal) * i.sale_rate) as cc_sale_value,
                    (sum(l.price_subtotal)) as eur_sale_value,
                    sum(l.quantity) as sale_quantity,
                    pt.categ_id as categ_id,
                    pt.classe as classe_id

                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         res_partner rp,
                         product_template pt,
                         product_product product
                    WHERE
                        l.invoice_id = i.id
                        and i.partner_id=rp.id
                        and product.id=l.product_id
                        and pt.id=product.product_tmpl_id
                        and i.type = 'out_refund'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        i.date_invoice, i.partner_id, rp.sector_id, rp.area_id, pt.categ_id,pt.classe, l.product_id, i.sale_rate, l.id


               )
        """)



class sale_recovery_tracking(models.Model):
    _name = "sale.recovery.tracking"
    _description = "Sale Recovery Tracking"
    _auto = False

    id = fields.Integer('ID')
    partner_id = fields.Many2one('res.partner','Customer')
    sector_id = fields.Many2one(comodel_name='res.partner.sector', string='Sector')
    area_id= fields.Many2one('res.partner.area', string='Area')
    charge_of_recovery= fields.Many2one('res.users', string='Charge of recovery')
    customs_code = fields.Char('Custom Code')
    property_account_receivable = fields.Many2one('account.account',string='Account')
    insurance_credit_limit = fields.Float(' CC Insurance Credit Limit')
    company_credit_limit = fields.Float('CC Company Credit Limit')
    commercial_credit = fields.Float(related='partner_id.commercial_credit', string=' CC Commercial Credit')
    cc_turnover = fields.Float('CC Turnover', digits=dp.get_precision('Account'))
    cc_turnover_m_1 = fields.Float('CC Turnover month-1', digits=dp.get_precision('Account'))
    cc_turnover_m_2 = fields.Float('CC Turnover month-2', digits=dp.get_precision('Account'))
    cc_turnover_m_3 = fields.Float('CC Turnover month-3',digits=dp.get_precision('Account'))
    cc_turnover_last_year = fields.Float('CC Turnover y-1', digits=dp.get_precision('Account'))
    cc_solde_m_1 = fields.Float('CC Solde month-1', digits=dp.get_precision('Account'))
    cc_solde_m_2 = fields.Float('CC Solde month-2', digits=dp.get_precision('Account'))
    cc_solde_m_3 = fields.Float('CC Solde month-3', digits=dp.get_precision('Account'))



    def init(self, cr):
        tools.drop_view_if_exists(cr, 'sale_recovery_tracking')
        now = datetime.now()
        y= now.year
        m= now.month

        if (m>1):
            m1=m-1
            y1=y
        else:
            m1=12
            y1=y-1

        if (m1>1):
            m2=m1-1
            y2=y1
        else:
            m2=12
            y2=y1-1

        if (m2>1):
            m3=m2-1
            y3=y2
        else:
            m3=12
            y3=y2-1

        if (m1<10):
            m1='0'+str(m1)
        if (m2<10):
            m2='0'+str(m2)
        if (m3<10):
            m3='0'+str(m3)
        date_m_1=str(y)+'-'+str(m)+'-'+'01'
        date_m_2=str(y1)+'-'+str(m1)+'-'+'01'
        date_m_3=str(y2)+'-'+str(m2)+'-'+'01'
        last_year=y-1
        cr.execute("""
           CREATE OR REPLACE view sale_recovery_tracking AS (
                SELECT
                   p.id as id,
                   p.id as partner_id,
                   p.sector_id as sector_id,
                   p.area_id as area_id,
                   p.charge_of_recovery as charge_of_recovery,
                   p.customs_code as customs_code,
                   CAST(coalesce((substring(ip.value_reference  FROM '[0-9]+')), '0') AS integer)as property_account_receivable,
                   p.insurance_credit_limit as insurance_credit_limit,
                   p.company_credit_limit as company_credit_limit,
                   (select sum(cc_turnover) from report_month_turnover rp where rp.partner_id=p.id) as cc_turnover,
                   (select sum(cc_turnover) from report_month_turnover rp where rp.partner_id=p.id and rp.month=%s and rp.year=%s) as cc_turnover_m_1,
                   (select sum(cc_turnover) from report_month_turnover rp where rp.partner_id=p.id and rp.month=%s and rp.year=%s) as cc_turnover_m_2,
                   (select sum(cc_turnover) from report_month_turnover rp where rp.partner_id=p.id and rp.month=%s and rp.year=%s) as cc_turnover_m_3,
                   (select sum(cc_turnover) from report_month_turnover rp where rp.partner_id=p.id and rp.year=%s) as cc_turnover_last_year,
                   (select sum(COALESCE(cb.debit,0) - COALESCE(cb.credit,0) ) from customer_balance cb where cb.partner_id=p.id and cb.date<%s) as cc_solde_m_1,
                   (select sum(COALESCE(cb.debit,0) - COALESCE(cb.credit,0) ) from customer_balance cb where cb.partner_id=p.id and cb.date<%s) as cc_solde_m_2,
                   (select sum(COALESCE(cb.debit,0) - COALESCE(cb.credit,0) ) from customer_balance cb where cb.partner_id=p.id and cb.date<%s) as cc_solde_m_3
                FROM res_partner p
                LEFT JOIN ir_property ip ON (ip.name='property_account_receivable' AND ip.res_id=CONCAT('res.partner,',p.id) AND ip.company_id=p.company_id)
                WHERE
                    p.active=TRUE AND p.customer=TRUE

                ORDER BY p.name
               )
        """,(str(m1),str(y1),str(m2),str(y2),str(m3),str(y3),str(last_year),date_m_1,date_m_2,date_m_3))