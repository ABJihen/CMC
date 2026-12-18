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



class report_month_account(models.Model):
    _name = "report.month.account"
    _description = "Report Month Account"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    partner_id = fields.Many2one('res.partner')
    invoice_id = fields.Many2one('account.invoice')
    cc_amount_untaxed = fields.Float('Invoice Currency HT',readonly=True)
    cc_amount_timbre = fields.Float('Company Currency TIMBRE',readonly=True)
    cc_amount_tva = fields.Float('Company Currency TVA',readonly=True)
    cc_amount_taxed = fields.Float('Company Currency TTC',readonly=True)
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_month_account')
        cr.execute("""
            CREATE OR REPLACE view report_month_account AS (
                SELECT 
                    MIN(a.id) AS id,
                    a.id AS invoice_id,
                    a.date_invoice AS date,
                    a.partner_id AS partner_id,
                    CASE WHEN a.type='out_invoice' THEN a.cc_amount_untaxed ELSE -1*a.cc_amount_untaxed END AS cc_amount_untaxed,
                    CASE WHEN a.type='out_invoice' THEN COALESCE(x.tax_amount,0) ELSE COALESCE(-1*x.tax_amount,0) END AS cc_amount_timbre,
                    COALESCE(x1.tax_amount,0) AS cc_amount_tva,
                    CASE WHEN a.type='out_invoice' THEN a.cc_amount_total ELSE -1*a.cc_amount_total END AS cc_amount_taxed,
                        to_char(date_trunc('day', a.date_invoice), 'YYYY') AS year,
                        to_char(date_trunc('day', a.date_invoice), 'MM') AS month,
                        to_char(date_trunc('day',a.date_invoice), 'YYYY-MM-DD') AS day
                FROM account_invoice a
                LEFT JOIN account_invoice_tax x ON x.invoice_id=a.id AND UPPER(x.name) like '%TIMBRE%'
                LEFT JOIN account_invoice_tax x1 ON x1.invoice_id=a.id AND UPPER(x1.name) like '%TVA%'
                WHERE a.type IN ('out_invoice','out_refund')
                
                GROUP BY 
                    a.id,
                    a.date_invoice,
                    a.partner_id,
                    x.tax_amount,
                    x1.tax_amount

               )
        """)


class report_rs_account(models.Model):
    _name = "report.rs.account"
    _description = "Report RS Account"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    partner_id = fields.Many2one('res.partner')
    tax_number=fields.Char(string='Tax Number', related="partner_id.tax_number", readonly=True)
    voucher_id = fields.Many2one('account.voucher')
    amount = fields.Float('RS amount',readonly=True)
    journal_id = fields.Many2one('account.journal')
    type=fields.Char('Type')
    
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_rs_account')
        cr.execute("""
            CREATE OR REPLACE view report_rs_account AS (
                SELECT 
                    MIN(a.id) AS id,
                    a.id AS voucher_id,
                    a.date AS date,
                    a.partner_id AS partner_id,
                    a.amount,
                    a.journal_id,
                    a.type,
                    to_char(date_trunc('day', a.date), 'YYYY') AS year,
                    to_char(date_trunc('day', a.date), 'MM') AS month,
                    to_char(date_trunc('day',a.date), 'YYYY-MM-DD') AS day
                FROM account_voucher a
                
                WHERE a.type IN ('receipt','payment')
                AND code like '%RS%'
                
                GROUP BY 
                    a.id,
                    a.date,
                    a.partner_id,
                    a.type,
                    a.amount,
                    a.journal_id

               )
        """)

   
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
