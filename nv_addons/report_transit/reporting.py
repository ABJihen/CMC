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

import datetime

from openerp import models, tools, fields, api, _
import time
import logging
_logger = logging.getLogger(__name__)



class report_refund_invoice(models.Model):
    _name = "report.refund.invoice"
    _auto = False
    
      
    def init(self, cr):
        
        tools.drop_view_if_exists(cr, 'report_refund_invoice')
        cr.execute(
            "CREATE OR REPLACE view report_refund_invoice AS ( "+
                "SELECT DISTINCT s.id                    AS reception,  "+
                                "s.type_declaration      AS declaration_reception, "+
                                "s.name                  AS num_reception, "+
                                "a.id                    AS refund, "+
                                "a.type_declaration      AS declaration_refund, "+
                                "a.amount_total          AS total_refund, "+
                                "a.cc_amount_total       AS cc_total_refund, "+
                                "s1.id                   AS delivery, "+
                                "s1.type_declaration     AS declaration_delivery, "+
                                "s1.name                 AS num_delivery, "+
                                "a1.id                   AS invoice, "+
                                "a1.type_declaration     AS declaration_invoice, "+
                                "a1.amount_total         AS total_invoice, "+
                                "a1.cc_amount_total      AS cc_total_invoice "+
                "FROM   stock_picking s "+
                       "LEFT JOIN account_invoice a ON a.id = s.invoice_id, "+
                       "stock_move m, "+
                       "stock_picking s1 "+
                       "LEFT JOIN account_invoice a1 ON a1.id = s1.invoice_id, "+
                       "stock_move m1 "+
                "WHERE  s.state = 'done' "+
                       "AND m.picking_id = s.id "+
                       "AND ( s.NAME LIKE '%R%'  OR s.NAME LIKE '%ret%' ) "+
                       "AND m1.id = m.origin_returned_move_id "+
                       "AND m1.picking_id = s1.id "+
                       "AND s.picking_type_id = 1)"
                
        )

class report_transit(models.Model):
    _name = "report.transit"
    _auto = False
    _order = "date_declaration, invoice_id"
    
    date_invoice = fields.Date('Date Invoice', readonly=True)
    invoice_id = fields.Many2one('account.invoice')
    partner_id = fields.Many2one('res.partner')
    resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], string='Resident', select=True)    
    date_declaration = fields.Date('Date Declaration', readonly=True)
    month = fields.Selection([('01','January'),('02','February'),('03','March'), ('04','April'),('05','May'), ('06','June'), ('07','July'), ('08','August'), ('09','September'),('10','October'), ('11','November'), ('12','December'),], string='Month',readonly=True , select=True)
    year = fields.Char('Year', size=4, readonly=True)
    day = fields.Char('Day', size=128, readonly=True)
    
    
    
    def init(self, cr):
        
        tools.drop_view_if_exists(cr, 'report_transit')
        cr.execute(
            "CREATE OR REPLACE view report_transit AS ( "+
               "SELECT MIN(s.id)   AS id, "+
                                        "s.id			AS invoice_id, "+
					"s.partner_id		AS partner_id, "+
					"s.date_invoice 		AS date_invoice , "+	
					"r.resident		AS resident, "+
					"CASE WHEN r.resident='R' THEN (s.date_invoice + interval '4 MONTH')::date "+ 
						 "ELSE (s.date_invoice + interval '2 MONTH')::date "+ 
					"END 			AS date_declaration , "+
					"CASE WHEN r.resident='R' THEN to_char(date_trunc('day',(s.date_invoice + interval '4 MONTH')::date), 'YYYY-MM-DD') "+ 
						 "ELSE to_char(date_trunc('day',(s.date_invoice + interval '2 MONTH')::date), 'YYYY-MM-DD') "+
					"END 			AS day , "+
					"CASE WHEN r.resident='R' THEN to_char(date_trunc('day',(s.date_invoice + interval '4 MONTH')::date), 'MM') "+ 
						 "ELSE to_char(date_trunc('day',(s.date_invoice + interval '2 MONTH')::date), 'MM') "+
					"END 			AS month,  "+
						"CASE WHEN r.resident='R' THEN to_char(date_trunc('day',(s.date_invoice + interval '4 MONTH')::date), 'YYYY')  "+
						 "ELSE to_char(date_trunc('day',(s.date_invoice + interval '2 MONTH')::date), 'YYYY') "+
					"END 		        AS year "+
					

				"FROM (	SELECT DISTINCT   "+ 
					  "ON (partner_id) id,  "+  
						  "partner_id, "+   
						  "date_invoice,  "+  
						  "transit_titre_id,  "+  
						  "sale_declaration_id "+
					  "FROM    account_invoice  "+  
					  "WHERE   (transit_titre_id IS NULL AND sale_declaration_id IS NULL ) "+
					  "AND	  type IN ( 'out_invoice' )  "+                         
					  "AND     date_invoice >=date_trunc('year', now()- interval '2 YEAR')::date "+   
					  "AND     type_declaration = 'Fin du mois' "+  							
					  "ORDER BY partner_id, date_invoice  "+
					 ") s, res_partner r "+
				"WHERE s.partner_id=r.id "+
                                "GROUP BY  s.id ,  s.partner_id, s.date_invoice, r.resident "+
				"ORDER BY s.date_invoice "     
				")"
        
        )