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



class report_voucher_titre(models.Model):
    _name = "report.voucher.titre"
    _description = "Report Voucher Titre"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    month = fields.Selection([('01','January'), ('02','February'), ('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    
    amount =  fields.Float('Amount',readonly=True)
    invoice_id = fields.Many2one('account.invoice')
    voucher_id = fields.Many2one('account.voucher')
    journal_id = fields.Many2one('account.journal')
    voucher_currency = fields.Many2one('res.currency','Voucher Currency', related='voucher_id.currency_id',readonly=True)
    partner_id = fields.Many2one('res.partner')
    
    invoice_date = fields.Date('Invoice Date', related='invoice_id.date_invoice',readonly=True)
    currency_id = fields.Many2one('res.currency','Currency', related='invoice_id.currency_id',readonly=True)
    amount_total = fields.Float('Invoice Amount',related='invoice_id.amount_total',readonly=True)
    cc_amount_total = fields.Float('Invoice Amount Company Currency',related='invoice_id.cc_amount_total',readonly=True)
        
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'report_voucher_titre')
        cr.execute("""            
            CREATE OR REPLACE view report_voucher_titre AS (
                SELECT MIN(l.id) AS id,
                    l.id AS voucher_line_id, 
                    v.date AS date, 
                    to_char(date_trunc('day',v.date), 'YYYY') as year,
                    to_char(date_trunc('day',v.date), 'MM') as month,
                    to_char(date_trunc('day',v.date), 'YYYY-MM-DD') as day,
                    l.amount AS amount, 
                    a.id AS invoice_id, 
                    v.id AS voucher_id,
                    v.partner_id AS partner_id,
                    j.id AS journal_id
                FROM account_voucher_line l
                LEFT JOIN account_voucher v ON l.voucher_id=v.id 
                LEFT JOIN res_partner p ON p.id=v.partner_id 
                LEFT JOIN account_move_line m ON m.id=l.move_line_id
                LEFT JOIN account_invoice a ON a.move_id=m.move_id
                LEFT JOIN account_journal j ON j.id=v.journal_id
                WHERE l.type='cr'
                    AND v.state='posted' 
                    AND v.type='receipt'
                    AND p.resident='N'
                    AND l.amount > 0
                    AND a.id IS NOT NULL
                    AND a.transit_titre_id IS NULL
                    AND UPPER(j.name) NOT LIKE '%RETENU%'
                    AND UPPER(j.name) NOT LIKE '%R/S%'
                    AND UPPER(j.name) NOT LIKE '%RS%'
                    
                GROUP BY 
                    l.id, 
                    v.date, 
                    l.amount, 
                    v.partner_id, 
                    a.id, 
                    v.id,
                    j.id
            )
        """)




   
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

