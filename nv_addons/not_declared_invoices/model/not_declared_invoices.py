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


# vue union report turnover salesmen to display the null turnover
class not_declared_invoices(models.Model):
    
    _name = "not.declared.invoices"
    _description = "NOT DECLARED INVOICES"
    _auto = False
    
               
             
    date = fields.Date(string='Date', readonly=True)
    year = fields.Char(string='Year', size=4, readonly=True)
    month = fields.Selection([('01','January'),('02','February'),('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    invoice_id = fields.Many2one('account.invoice', string='Invoice')
    partner_id = fields.Many2one('res.partner', string='Partner')
    resident = fields.Selection(related='partner_id.resident', string='Partner')
    amount_total=fields.Float(string='Amount (EUR)')
    cc_amount_total=fields.Float(string='Amount (TND)')
    type_declaration = fields.Char(string='Type de declaration')
    state = fields.Selection([
            ('open','Open'),
            ('paid','Paid'),
        ], 'Status',readonly=True)
    
            
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'not_declared_invoices')
        cr.execute("""
            CREATE OR REPLACE view not_declared_invoices AS (
                SELECT MIN(i.id) AS id,
                        i.date_invoice                                                  AS date, 
                        to_char(date_trunc('day', i.date_invoice ), 'YYYY')             AS year,
                        to_char(date_trunc('day', i.date_invoice ), 'MM')               AS month,
                        i.id                                                            AS invoice_id, 
                        i.partner_id                                                    AS partner_id, 
                        CASE WHEN i.type='out_invoice'
                            THEN i.amount_total ELSE -1*i.amount_total END              AS amount_total,  
                        CASE WHEN i.type='out_invoice'
                            THEN i.cc_amount_total ELSE -1*i.cc_amount_total END        AS cc_amount_total,
                        i.type_declaration                                              AS type_declaration,
                        i.state                                                         AS state
                        
                        
                FROM account_invoice i                
                
                WHERE i.type IN ('out_invoice','out_refund')
                AND i.sale_declaration_id IS NULL
                AND i.state NOT IN ('draft','cancel')
                AND i.type_declaration IS NOT NULL
                
                GROUP BY i.id, i.date_invoice , i.amount_total,  i.cc_amount_total
                ORDER BY i.date_invoice        
               )
        """)


    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
