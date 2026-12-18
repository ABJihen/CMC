# -*- coding: utf-8 -*-

from openerp import models, fields, api, _,tools
import logging
logging.basicConfig(level=logging.exception)
_logger = logging.getLogger(__name__)




class product_category(models.Model):
    _name = "product.category"
    _inherit = ['product.category']

    subclasse = fields.Boolean(string='Sub Class', track_visibility='onchange')
   
class product_template(models.Model):
    _inherit = "product.template"

    @api.one
    @api.depends('categ_id')
    def _compute_sub_class(self):
        sub_class = self.categ_id
        test = 1
        #_logger.info('sub_class.subclasse %s', sub_class.subclasse)
        if sub_class.subclasse == False:
            #_logger.info('False')
            while test == 1:
                #_logger.info('sub_class.parent_id %s', sub_class.parent_id)
                #_logger.info('sub_class.parent_id.subclasse %s', sub_class.parent_id.subclasse)
                if sub_class.parent_id and sub_class.parent_id.subclasse== False:
                    sub_class = sub_class.parent_id
                else:
                    if sub_class.parent_id and sub_class.parent_id.subclasse== True:
                        sub_class = sub_class.parent_id                   
                    test = 2
        if sub_class.subclasse== True:
            self.sub_class = sub_class
        
    sub_class = fields.Many2one('product.category', compute='_compute_sub_class', string="Sub Class", store=True, copy=False)

class report_category_turnover(models.Model):
    _name = "report.category.turnover"
    _inherit = ["report.category.turnover"]
    _auto = False
    
    
   
    
    product_subclasse_id =fields.Many2one('product.category', 'Product Sub Class', readonly=True)
    

    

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
                        pt.classe as product_classe_id,
                        pt.sub_class as product_subclasse_id,
                        p.group_id as group_id
                    FROM line_invoice_refund l 
                    LEFT JOIN product_product product on ( l.product_id = product.id)
                    LEFT JOIN product_template pt on (pt.id=product.product_tmpl_id)                        
                    LEFT JOIN product_category pc on (pc.id=pt.categ_id )                   
                    LEFT JOIN res_partner p on (l.partner_id=p.id)
                     
                    WHERE     
                         l.type in ('out_invoice','out_refund')
               
                    GROUP BY
                        l.product_id,
                        pc.id,
                        l.date,
                        l.partner_id,
                        pt.classe,
                        pt.sub_class,
                        p.group_id
                        
               )
        """)