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


class report_month_turnover(models.Model):
    _inherit = "report.month.turnover"
    _description = "Turnover Statistics"
    _auto = False
    
    
    group_id = fields.Many2one('res.partner','Groupe')
    
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_month_turnover')
        cr.execute("""
            CREATE OR REPLACE view report_month_turnover AS (
                SELECT
                        min(i.id) as id,
                        i.date as date,
                        i.partner_id as partner_id,
                        p.state_id as state_id,
                        p.group_id as group_id,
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
                         p.state_id,
                         p.group_id
                    ORDER BY
                         i.date ASC

               )
        """)



class report_category_turnover(models.Model):
    _inherit = "report.category.turnover"
    _description = "Turnover Statistics"
    _auto = False
    
    
    
    group_id = fields.Many2one('res.partner','Groupe')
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
                        p.group_id as group_id
                    FROM line_invoice_refund l 
                    LEFT JOIN product_product product on ( l.product_id = product.id)
                    LEFT JOIN product_template pt on (pt.id=product.product_tmpl_id)                        
                    LEFT JOIN product_category pc on (pc.id=pt.categ_id ),
                    res_partner p
                     
                    WHERE     
                         l.type in ('out_invoice','out_refund')
                         and l.partner_id=p.id

                
                    GROUP BY
                        l.product_id,
                        pc.id,
                        l.date,
                        l.partner_id,
                        pt.classe,
                        p.group_id
                        
               )
        """)