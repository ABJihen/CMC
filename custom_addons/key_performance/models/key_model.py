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

    
# key 57: rate purchase partner convention 
class value_purchase(models.Model):
    _name = "value.purchase."
    _description = "Value Purchase"
    _auto = False

    year = fields.Char('Year', size=4, readonly=True)
    cc_amount = fields.Float('Amont TND', required=True)    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'value_purchase')
        cr.execute("""
            CREATE OR REPLACE view value_purchase AS (
                   SELECT
                        min(i.id) as id,
                        (select extract('year' from i.date_invoice)) as year,
                        round((sum(i.amount_total * i.rate) * 100) / (select sum(amount_total * rate) from account_invoice where type = 'in_invoice' and state not in ('draft','cancel') and (select extract('year' from i.date_invoice)) = (select extract('year' from i.date_invoice))), 3) as cc_amount
                    FROM
                         account_invoice i,
                         res_partner p
                    WHERE 
                        p.id=i.partner_id 
                        and p.partnership_agreement =True
                        and i.type = 'in_invoice'
                        and i.state not in ('draft', 'cancel')                   
                   GROUP BY
                       (select extract('year' from i.date_invoice)),
                       i.date_invoice
               UNION         
                 SELECT
                        min(i.id) as id,
                        (select extract('year' from i.date_invoice)) as year,
                        round((sum(i.amount_total * i.rate * (-1)) * 100) / (select sum(amount_total * rate) from account_invoice where type = 'in_refund' and state not in ('draft','cancel') and (select extract('year' from i.date_invoice)) = (select extract('year' from date_invoice))), 3) as cc_amount
                    FROM
                         account_invoice i,
                         res_partner p
                    WHERE 
                        p.id=i.partner_id 
                        and p.partnership_agreement =True
                        and i.type = 'in_refund'
                        and i.state not in ('draft', 'cancel')                   
                   GROUP BY
                       (select extract('year' from i.date_invoice)),
                       i.date_invoice

               )
        """)  
        
class value_purchase_convention(models.Model):
    _name = "value.purchase.convention"
    _description = "Value Purchase Statistics"
    _auto = False

    year = fields.Char('Year', size=4, readonly=True)
    cc_amount = fields.Float('Amont TND', required=True)    

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'value_purchase_convention')
        cr.execute("""
            CREATE OR REPLACE view value_purchase_convention AS (
                   SELECT
                        min(id) as id,
                        year as year,
                        sum(cc_amount) as cc_amount
                    FROM
                         value_purchase                  
                   GROUP BY
                       year

               )
        """)  

              
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4: