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


class report_month_turnover_zone(models.Model):
    _name = "report.month.turnover.zone"
    _description = "Turnover Statistics"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    partner_id = fields.Many2one('res.partner')
    zone=fields.Char(related='partner_id.area_id.name', string='Zone')
    state_id = fields.Many2one('res.country.state')
    turnover = fields.Float('Invoice Currency Turnover',readonly=True)
    cc_turnover = fields.Float('Company Currency Turnover',readonly=True)
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_month_turnover_zone')
        cr.execute("""
            CREATE OR REPLACE view report_month_turnover_zone AS (
                SELECT
                        min(i.id) as id,
                        i.date as date,
                        i.partner_id as partner_id,
                        p.state_id as state_id,
                        a.name as zone,
                        to_char(date_trunc('day',i.date), 'YYYY') as year,
                        to_char(date_trunc('day',i.date), 'MM') as month,
                        to_char(date_trunc('day',i.date), 'YYYY-MM-DD') as day,
                        sum(i.amount_total) as turnover,
                        sum(i.cc_amount_total) as cc_turnover
                    FROM 
                        report_invoice_refund i,
                        res_partner p LEFT JOIN  res_partner_area a ON p.area_id=a.id
                    WHERE
                        p.id = i.partner_id
                        and i.type in ('out_invoice','out_refund')
                        and i.state not in ('draft', 'cancel')
                    GROUP BY 
                         i.amount_total,
                         i.partner_id,
                         i.date,
                         p.state_id,
                         a.name
                    ORDER BY
                         i.date ASC

               )
        """)




'''class res_partner(models.Model):
    _inherit = "res.partner" 
    
    area_id= fields.Many2one('res.partner.area', string='Area', required=True)'''
    
    

    
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
