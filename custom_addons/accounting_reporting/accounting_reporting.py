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


class line_invoice_refund(models.Model):
    _name = "line.invoice.refund"
    _description = "Turnover Statistics"
    _auto = False
     
    date = fields.Date('Date', readonly=True)
    subtotal = fields.Float('Turnover', required=True)
    sale_rate = fields.Float('Sale Rate', required=True)
    partner_id = fields.Many2one('res.partner')
    id = fields.Integer('id', readonly=True)
    state =  fields.Char('State', readonly=True)
    type = fields.Char('Type', readonly=True) 
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'line_invoice_refund')
        cr.execute("""
            CREATE OR REPLACE view line_invoice_refund AS (
                SELECT
                        l.id as id,
                        i.date_invoice as date,
                        i.partner_id as partner_id,
                        l.price_subtotal as subtotal,
                        i.sale_rate as sale_rate,
                        l.product_id as product_id,
                        i.type as type,
                        i.state as state
                    FROM
                         account_invoice_line l, 
                         account_invoice i
                         
                    WHERE 
                        l.invoice_id = i.id 
                        and i.type = 'out_invoice'
                        and i.state not in ('draft', 'cancel')
                        
                 UNION        
                        
                 SELECT
                        l.id as id,
                        i.date_invoice as date,
                        i.partner_id as partner_id,
                        (l.price_subtotal*(-1)) as subtotal,
                        i.sale_rate as sale_rate,
                        l.product_id as product_id,
                        i.type as type,
                        i.state as state
                   FROM
                         account_invoice_line l, 
                         account_invoice i
                         
                    WHERE 
                        l.invoice_id = i.id 
                        and i.type = 'out_refund'
                        and i.state not in ('draft', 'cancel')
                                        
               )
        """)


class report_category_turnover(models.Model):
    _name = "report.category.turnover"
    _description = "Turnover Statistics"
    _auto = False
    
    
    #def search(self, cr, uid, args, offset=0, limit=None, order=None,
            #context=None, count=False):
        #if not context:
            #context = {}
        #return super(report_category_turnover, self).search(cr, uid, args, offset, limit, order, context=context, count=count)
        
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'),('02','February'),('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    categ_id = fields.Many2one('product.category', 'Product Category',readonly=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    turnover = fields.Float('Turnover', required=True)
    cc_turnover = fields.Float('CC Turnover', required=True)
    product_classe_id =fields.Many2one('product.category', 'Product Classe', readonly=True)
    partner_id =fields.Many2one('res.partner')
    state_id =fields.Many2one('res.country.state', 'State', related='partner_id.state_id', readonly=True)

    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_category_turnover')
        cr.execute("""
            CREATE OR REPLACE view report_category_turnover AS (
                SELECT
                        min(l.id) as id,
                        l.date as date,
                        l.partner_id as partner_id,
                        to_char(date_trunc('day',l.date), 'YYYY') as year,
                        to_char(date_trunc('day',l.date), 'MM') as month,
                        to_char(date_trunc('day',l.date), 'YYYY-MM-DD') as day,
                        sum(l.subtotal) as turnover, 
                        sum(l.subtotal * l.sale_rate) as cc_turnover, 
                        l.product_id as product_id,
                        pc.id as categ_id,
                        pt.classe as product_classe_id
                    FROM line_invoice_refund l 
                    LEFT JOIN product_product product on ( l.product_id = product.id)
                    LEFT JOIN product_template pt on (pt.id=product.product_tmpl_id)                        
                    LEFT JOIN product_category pc on (pc.id=pt.categ_id )
                     
                    WHERE     
                         l.type in ('out_invoice','out_refund')

                
                    GROUP BY
                        l.product_id,
                        pc.id,
                        l.date,
                        l.partner_id,
                        pt.classe
                        
               )
        """)



class report_invoice_refund(models.Model):
    _name = "report.invoice.refund"
    _description = "Turnover Statistics"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    amount_total = fields.Float('amount_total',readonly=True)
    cc_amount_total = fields.Float('cc_amount_total',readonly=True)
    partner_id =fields.Many2one('res.partner')
    id =  fields.Integer('id', readonly=True)
    state =  fields.Char('State', readonly=True)
    type = fields.Char('Type', readonly=True)

    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_invoice_refund')
        cr.execute("""
            CREATE OR REPLACE view report_invoice_refund AS (
                SELECT
                        i.id  as id,
                        i.date_invoice as date,
                        i.partner_id as partner_id,
                        i.amount_total as amount_total,
                        i.cc_amount_total as cc_amount_total,
                        i.type as type,
                        i.state as state
                    FROM 
                        account_invoice i                          
                    WHERE 
                        i.type in ('out_invoice')
                        and i.state not in ('draft', 'cancel')
                        and i.number NOT LIKE '%MGR%'

                UNION
                SELECT
                        i.id  as id,
                        i.date_invoice as date,
                        i.partner_id as partner_id,
                        (i.amount_total*(-1)) as amount_total,
                        (i.cc_amount_total*(-1)) as cc_amount_total,
                        i.type as type,
                        i.state as state
                         
                    FROM 
                        account_invoice i                          
                    WHERE 
                        i.type in ('out_refund')
                        and i.state not in ('draft', 'cancel')
                        and i.number NOT LIKE '%MGR%'
               )
        """)


class report_month_turnover(models.Model):
    _name = "report.month.turnover"
    _description = "Turnover Statistics"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    partner_id = fields.Many2one('res.partner')
    state_id = fields.Many2one('res.country.state')
    turnover = fields.Float('Invoice Currency Turnover',readonly=True)
    cc_turnover = fields.Float('Company Currency Turnover',readonly=True)
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_month_turnover')
        cr.execute("""
            CREATE OR REPLACE view report_month_turnover AS (
                SELECT
                        min(i.id) as id,
                        i.date as date,
                        i.partner_id as partner_id,
                        p.state_id as state_id,
                        to_char(date_trunc('day',i.date), 'YYYY') as year,
                        to_char(date_trunc('day',i.date), 'MM') as month,
                        to_char(date_trunc('day',i.date), 'YYYY-MM-DD') as day,
                        sum(i.amount_total) as turnover,
                        sum(i.cc_amount_total) as cc_turnover
                    FROM 
                        report_invoice_refund i,
                        res_partner p
                    WHERE
                        p.id = i.partner_id
                        and i.type in ('out_invoice','out_refund')
                        and i.state not in ('draft', 'cancel')
                    GROUP BY 
                         i.amount_total,
                         i.partner_id,
                         i.date,
                         p.state_id
                    ORDER BY
                         i.date ASC

               )
        """)



class report_salesman_turnover(models.Model):
    _name = "report.salesman.turnover"
    _description = "Turnover Salesman Statistics"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category',readonly=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    turnover = fields.Float('Turnover', required=True)
    cc_turnover = fields.Float('CC Turnover', required=True)
    product_classe_id = fields.Many2one('product.category', 'Product Category', readonly=True)
    partner_id = fields.Many2one('res.partner', 'Partner')
    salesman_id = fields.Many2one('res.partner', 'Salesman')
    
            
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_salesman_turnover')
        cr.execute("""
            CREATE OR REPLACE view report_salesman_turnover AS (
               SELECT
                        l.id as id,
                        i.date_invoice date,
                        i.partner_id as partner_id,
                        sum(l.price_subtotal) as turnover,
                        sum(l.price_subtotal * i.sale_rate) as cc_turnover, 
                        l.product_id as product_id,
                        pt.categ_id as categ_id,
                        pt.classe as product_classe_id,
                        r.salesman_id as salesman_id 
                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc,
                         partner_categ_rel r,
                         res_partner p
                        
                    WHERE  
                        pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id
                        and product.id=l.product_id
                        and l.invoice_id=i.id
                        and i.partner_id=r.partner_id
                        and i.partner_id=p.id
                        and p.active=True
                        and (pc.id=r.categ_id or pc.id in ( WITH RECURSIVE nodes(id) AS (
                        SELECT s1.id
                        FROM product_category s1  WHERE s1.parent_id = r.categ_id
                        UNION
                        SELECT s2.id
                        FROM product_category s2, nodes s1 WHERE s2.parent_id = s1.id
                        )
                        SELECT * FROM nodes  )    )                   
                        and i.type='out_invoice'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        l.product_id,
                        pt.categ_id,
                        r.salesman_id,
                        i.partner_id,
                        l.price_subtotal,
                        i.date_invoice,
                        pt.classe,
                        l.id
                       
                UNION
                SELECT
                        l.id as id,
                        i.date_invoice date,
                        i.partner_id as partner_id,
                        sum(l.price_subtotal*(-1)) as turnover,
                        sum((l.price_subtotal*(-1)) * i.sale_rate) as cc_turnover, 
                        l.product_id as product_id,
                        pt.categ_id as categ_id,
                        pt.classe as product_classe_id,
                        r.salesman_id as salesman_id
                        
                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_template pt, 
                         product_product product,
                         product_category pc,
                         partner_categ_rel r,
                         res_partner p
                         
                    WHERE 
                        
                        pt.id=product.product_tmpl_id 
                        and pc.id=pt.categ_id
                        and product.id=l.product_id
                        and l.invoice_id=i.id
                        and i.partner_id=r.partner_id
                        and p.id = i.partner_id
                        and p.active = True
                        and (pc.id=r.categ_id or pc.id in ( WITH RECURSIVE nodes(id) AS (
                        SELECT s1.id
                        FROM product_category s1  WHERE s1.parent_id = r.categ_id
                        UNION
                        SELECT s2.id
                        FROM product_category s2, nodes s1 WHERE s2.parent_id = s1.id
                        )
                        SELECT * FROM nodes  )  )  
                        
                        and i.type='out_refund'
                        and i.state not in ('draft', 'cancel')
                    GROUP BY
                        l.product_id,
                        pt.categ_id,
                        r.salesman_id,
                        i.partner_id,
                        l.price_subtotal,
                        i.date_invoice,
                        pt.classe,
                        l.id
                        
                        
               )
        """)




# vue union report turnover salesmen to display the null turnover
class report_salesman_categ_turnover_null(models.Model):
    
    _name = "report.salesman.categ.turnover.null"
    _description = "Turnover null Salesman Statistics"
    _auto = False
     
    date = fields.Date('Date', readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category',readonly=True)
    turnover = fields.Float('Turnover', required=True)
    cc_turnover = fields.Float('CC Turnover', required=True)
    partner_id = fields.Many2one('res.partner', 'Partner')
    salesman_id = fields.Many2one('res.partner', 'Salesman')
    id =  fields.Integer('id', readonly=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    product_classe_id = fields.Many2one('product.category', 'Product Category', readonly=True)
    
            
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_salesman_categ_turnover_null')
        cr.execute("""
            CREATE OR REPLACE view report_salesman_categ_turnover_null AS (
               SELECT
                        CAST (('1' || t.id) AS INTEGER) as id,
                        t.date as date,
                        t.turnover as turnover,
                        t.cc_turnover as cc_turnover,
                        t.partner_id as partner_id,
                        t.categ_id as categ_id,
                        t.salesman_id as salesman_id,
                        t.product_id as product_id,
                        t.product_classe_id as product_classe_id
                        
                    FROM
                        report_salesman_turnover t
                        
                UNION 
                SELECT
                        CAST (('2' || r.id) AS INTEGER) as id,
                        null as date,
                        null as turnover,
                        null as cc_turnover,
                        r.partner_id as partner_id,
                        r.categ_id as categ_id,
                        r.salesman_id as salesman_id,
                        null as product_id,
                        null as product_classe_id
                       
                         
                    FROM
                        partner_categ_rel r    
        
               )
        """)


class report_salesman_user_categ_turnover_null(models.Model):
    
    _name = "report.salesman.user.categ.turnover.null"
    _description = "Turnover null Salesman per User Statistics"
    _auto = False
     
    date = fields.Date('Date', readonly=True)
    categ_id = fields.Many2one('product.category', 'Product Category',readonly=True)
    turnover = fields.Float('Turnover', required=True)
    cc_turnover = fields.Float('CC Turnover', required=True)
    partner_id = fields.Many2one('res.partner', 'Partner')
    salesman_id = fields.Many2one('res.partner', 'Salesman')
    id =  fields.Integer('id', readonly=True)
    product_id = fields.Many2one('product.product', 'Product',readonly=True)
    product_classe_id = fields.Many2one('product.category', 'Product Category', readonly=True)
    
            
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_salesman_user_categ_turnover_null')
        cr.execute("""
            CREATE OR REPLACE view report_salesman_user_categ_turnover_null AS (
               SELECT
                        CAST (('1' || t.id) AS INTEGER) as id,
                        t.date as date,
                        t.turnover as turnover,
                        t.cc_turnover as cc_turnover,
                        t.partner_id as partner_id,
                        t.categ_id as categ_id,
                        t.salesman_id as salesman_id,
                        t.product_id as product_id,
                        t.product_classe_id as product_classe_id
                       
                    FROM
                        report_salesman_turnover t
                        
                UNION 
                SELECT
                        CAST (('2' || r.id) AS INTEGER) as id,
                        null as date,
                        null as turnover,
                        null as cc_turnover,
                        r.partner_id as partner_id,
                        r.categ_id as categ_id,
                        r.salesman_id as salesman_id,
                        null as product_id,
                        null as product_classe_id
                        
                         
                    FROM
                        partner_categ_rel r    
        
               )
        """)




class res_partner(models.Model):

    _inherit = "res.partner"       
                



class line_invoice_margin(models.Model):
    _name = "line.invoice.margin"
    _description = "Line Invoice Margin"
    _auto = False



    id =  fields.Integer('id', readonly=True)
    date = fields.Date('Date', readonly=True)
    invoice_number = fields.Char('Invoice Number')
    product_classe_id = fields.Many2one('product.category', 'Product Classe')
    categ_id = fields.Many2one('product.category','Product Category')
    partner_id = fields.Many2one('res.partner','Partner')
    product_id = fields.Many2one('product.product', 'Product')
    list_price=fields.Float(string='Public price', digits=dp.get_precision('Account'))
    standard_price=fields.Float(related='product_id.standard_price', string='Standard price', store=False)
    sale_price = fields.Float('Sale Price', digits=dp.get_precision('Account'), group_operator='avg')
    cost_price = fields.Float('Cost Price', digits=dp.get_precision('Account'), group_operator='avg')
    sale_quantity = fields.Float('Sale Quantity', )
    sale_total = fields.Float('Sale Total', digits=dp.get_precision('Account'))
    cost_total = fields.Float('Cost Total', digits=dp.get_precision('Account') )
    last_price_purchase = fields.Float('Last price purchase', digits=dp.get_precision('Account'))
    cost_price_purchase = fields.Float('Cost price purchase', digits=dp.get_precision('Account'))
    salesman_id = fields.Many2one('res.partner', 'Salesman')
    supplier = fields.Many2one('res.partner', 'Supplier' )
    margin = fields.Float('Margin', digits=dp.get_precision('Account'), group_operator='avg')
      
    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'line_invoice_margin')
        cr.execute("""
            CREATE OR REPLACE view line_invoice_margin AS (
                SELECT
                        l.id as id,
                        i.date_invoice as date,
                        i.number as invoice_number,
                        i.partner_id as partner_id,
                        l.product_id as product_id,
                        pt.classe as product_classe_id,
                        pt.categ_id as categ_id,
                        pt.currency_list_price * (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN 
                        (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END)) as list_price,
                        ((l.price_unit *(1-(l.discount /100)) )* (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN
                        (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END))) as sale_price,
                        pt.purchase_cost_price as cost_price,
                        l.quantity as sale_quantity,
                        ((l.price_unit * (1-(l.discount /100)) ) * l.quantity * (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN
                        (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END))) sale_total,
                        (NULLIF(pt.purchase_cost_price ,0)* l.quantity) as cost_total,

                        (select ((il.price_unit * (1-(il.discount /100)) * (u.factor/( CASE WHEN ( select psu.factor from product_template ptd, product_product prd, product_uom psu
                         where prd.id=il.product_id and prd.product_tmpl_id=ptd.id and ptd.uom_id=psu.id )=0 THEN 1 END ) ) * ip.rate) )
                            from account_invoice_line il, account_invoice ip, product_uom u
                            where il.invoice_id = ip.id and ip.type = 'in_invoice' and u.id = il.uos_id
                            and ip.state not in ('draft', 'cancel') and l.product_id = il.product_id
                            and ip.date_invoice < i.date_invoice order by ip.date_invoice DESC FETCH FIRST 1 ROWS ONLY) as last_price_purchase,

                        (select il.prix_revient_unitaire from account_invoice_line il, account_invoice ip, product_uom u
                            where il.invoice_id = ip.id and ip.type = 'in_invoice' and u.id = il.uos_id
                            and ip.state not in ('draft', 'cancel') and l.product_id = il.product_id
                            and ip.date_invoice < i.date_invoice order by ip.date_invoice DESC FETCH FIRST 1 ROWS ONLY) as cost_price_purchase,

                        (select ip.partner_id from account_invoice_line il, account_invoice ip
                            where il.invoice_id = ip.id and ip.type = 'in_invoice'
                            and ip.state not in ('draft', 'cancel') and l.product_id = il.product_id
                             and ip.date_invoice < i.date_invoice order by ip.date_invoice DESC FETCH FIRST 1 ROWS ONLY) as supplier,
                        (select pr_rel.salesman_id from  partner_categ_rel pr_rel where pr_rel.partner_id=i.partner_id 
                        and pr_rel.categ_id=pt.classe) as salesman_id,   

                        ((((l.price_unit * (1-(l.discount /100)) )  * l.quantity * (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN
                            (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END))) /
                            (NULLIF(pt.purchase_cost_price ,0) * NULLIF(l.quantity,0) ))-1 ) * 100 as margin
                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_product pp,
                         product_template pt

                    WHERE
                        l.invoice_id = i.id
                        and i.type = 'out_invoice'
                        and i.state not in ('draft', 'cancel')
                        and pp.id=l.product_id
                        and pp.product_tmpl_id=pt.id
            UNION
                SELECT
                        l.id as id,
                        i.date_invoice as date,
                        i.number as invoice_number,
                        i.partner_id as partner_id,
                        l.product_id as product_id,
                        pt.classe as product_classe_id,
                        pt.categ_id as categ_id,
                        pt.currency_list_price * (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END)) as list_price,
                        ((l.price_unit * (1-(l.discount /100)) )* (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN
                        (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END))) as sale_price,
                        pt.purchase_cost_price as cost_price,
                        l.quantity * -1 as sale_quantity,
                        ((l.price_unit * (1-(l.discount /100)) ) * l.quantity * (i.cc_amount_total/ (CASE WHEN i.amount_total=0 THEN
                            (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END)) * -1) as sale_total,
                        (NULLIF(pt.purchase_cost_price ,0)* l.quantity * -1) as cost_total,
                        (select ((il.price_unit * (1-(il.discount /100)) * (u.factor/(CASE WHEN ( select psu.factor from product_template ptd, product_product prd, product_uom psu 
                        where prd.id=il.product_id and prd.product_tmpl_id=ptd.id and ptd.uom_id=psu.id )=0 THEN 1 END ) ) * ip.rate) )
                            from account_invoice_line il, account_invoice ip, product_uom u
                            where il.invoice_id = ip.id and ip.type = 'in_invoice' and u.id = il.uos_id
                            and ip.state not in ('draft', 'cancel') and l.product_id = il.product_id
                            and ip.date_invoice < i.date_invoice order by ip.date_invoice DESC FETCH FIRST 1 ROWS ONLY) as last_price_purchase,
                        (select il.prix_revient_unitaire from account_invoice_line il, account_invoice ip, product_uom u
                              where il.invoice_id = ip.id and ip.type = 'in_invoice' and u.id = il.uos_id
                              and ip.state not in ('draft', 'cancel') and l.product_id = il.product_id
                              and ip.date_invoice < i.date_invoice order by ip.date_invoice DESC FETCH FIRST 1 ROWS ONLY) as cost_price_purchase,
                        (select ip.partner_id from account_invoice_line il, account_invoice ip
                              where il.invoice_id = ip.id and ip.type = 'in_invoice'
                              and ip.state not in ('draft', 'cancel') and l.product_id = il.product_id
                              and ip.date_invoice < i.date_invoice order by ip.date_invoice DESC FETCH FIRST 1 ROWS ONLY) as supplier,
                        (select pr_rel.salesman_id from  partner_categ_rel pr_rel where pr_rel.partner_id=i.partner_id 
                        and pr_rel.categ_id=pt.classe) as salesman_id, 
                        ((((l.price_unit * (1-(l.discount /100)) )  * l.quantity * (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN
                            (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END)))/
                            (NULLIF(pt.purchase_cost_price ,0) * NULLIF(l.quantity,0)))-1 ) * 100 as margin
                    FROM
                         account_invoice_line l,
                         account_invoice i,
                         product_product pp,
                         product_template pt

                    WHERE
                        l.invoice_id = i.id
                        and i.type = 'out_refund'
                        and i.state not in ('draft', 'cancel')
                        and pp.id=l.product_id
                        and pp.product_tmpl_id=pt.id


            UNION
                SELECT
                        l.id as id,
                        i.date_invoice as date,
                        i.number as invoice_number,
                        i.partner_id as partner_id,
                        null as product_id,
                        null as product_classe_id,
                        null as categ_id,
                        null as list_price,
                        ((l.price_unit * (1-(l.discount /100)) )* (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN
                        (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END))) as sale_price,
                        null as cost_price,
                        l.quantity as sale_quantity,
                        ((l.price_unit * (1-(l.discount /100)) ) * l.quantity * (i.cc_amount_total/ (CASE WHEN i.amount_total=0 THEN
                        (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END))) as sale_total,
                        null as cost_total,
                        null as last_price_purchase,
                        null as cost_price_purchase,
                        null as supplier,
                        null as salesman_id,
                        100 as margin
                    FROM
                         account_invoice_line l,
                         account_invoice i


                    WHERE
                        l.invoice_id = i.id
                        and i.type = 'out_invoice'
                        and i.state not in ('draft', 'cancel')
                        and l.product_id is null
                UNION
                SELECT
                        l.id as id,
                        i.date_invoice as date,
                        i.number as invoice_number,
                        i.partner_id as partner_id,
                        null as product_id,
                        null as product_classe_id,
                        null as categ_id,
                        null as list_price,
                        ((l.price_unit * (1-(l.discount /100)) )* (i.cc_amount_total/(CASE WHEN i.amount_total=0 THEN
                        (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END))) as sale_price,
                        null as cost_price,
                        l.quantity * -1 as sale_quantity,
                        ((l.price_unit * (1-(l.discount /100)) ) * l.quantity * (i.cc_amount_total/ (CASE WHEN i.amount_total=0 THEN
                        (CASE WHEN i.cc_amount_total=0 THEN 1 ELSE i.cc_amount_total END) ELSE i.amount_total END))) * -1 as sale_total,
                        null as cost_total,
                        null as last_price_purchase,
                        null as cost_price_purchase,
                        null as supplier,
                        null as salesman_id,
                        100 as margin
                    FROM
                         account_invoice_line l,
                         account_invoice i


                    WHERE
                        l.invoice_id = i.id
                        and i.type = 'out_refund'
                        and i.state not in ('draft', 'cancel')
                        and l.product_id is null
               )
        """)


class product_variation_price(models.Model):
    _name = "product.variation.price"
    _description = "Product variation price"
    _auto = False
     
    year = fields.Char('Year', size=4, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'), ('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December')], 'Month',readonly=True)
    id = fields.Integer('id', readonly=True)
    partner_id = fields.Many2one('res.partner','Partner')
    product_id = fields.Many2one('product.product', 'Product')
    sale_price_max = fields.Float('Sale Price MAX', digits=dp.get_precision('Account'), group_operator='max')
    sale_price_min = fields.Float('Sale Price MIN', digits=dp.get_precision('Account'), group_operator='min')
    variation = fields.Float('Margin', digits=dp.get_precision('Account'), group_operator='avg')
    product_classe_id = fields.Many2one('product.category', 'Product Classe')
    categ_id = fields.Many2one('product.category','Product Category')
    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'product_variation_price')
        cr.execute("""
            CREATE OR REPLACE view product_variation_price AS (
               SELECT
                      
                        m.product_id as product_id,                        
                        to_char(date_trunc('day',l.date_invoice), 'YYYY') as year,
                        to_char(date_trunc('day',l.date_invoice), 'MM') as month,
                        m.partner_id as partner_id,
                        pt.classe as product_classe_id,
                        pt.categ_id as categ_id,
                        min(m.id) as id,
                        max(m.price_unit) as sale_price_max,
                        min(m.price_unit) as sale_price_min,
                        ((max(m.price_unit)-min(m.price_unit))/ NULLIF(min(m.price_unit),0)) * 100 as variation
                    FROM
                        account_invoice_line m ,
                        account_invoice l,
                        product_product pp,
                        product_template pt

                  where
                        m.invoice_id = l.id 
                        and l.type = 'out_invoice'
                        and l.state not in ('draft', 'cancel')
                        and pp.id=m.product_id
                        and pp.product_tmpl_id=pt.id
                  group by 
                  m.product_id,
                  m.partner_id,
                  pt.categ_id,
                  pt.classe,
                  year,
                  month
                                    
               )
        """)

product_variation_price()


class partner_categ_rel(models.Model):

    _inherit = "partner.categ.rel" 
    
    

    
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
