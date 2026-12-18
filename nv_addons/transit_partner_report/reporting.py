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

class report_transit_all(models.Model):
    _name = "report.transit.all"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    date_done = fields.Date('Date Transfert', readonly=True)
    partner_id = fields.Many2one('res.partner')
    resident = fields.Selection('Resident', related='partner_id.resident')
    picking_id = fields.Many2one('stock.picking')
    invoice_id = fields.Many2one('account.invoice')
    currency_id=fields.Many2one ('res.currency' , related='invoice_id.currency_id')
    company_currency_id=fields.Many2one ('res.currency', related='invoice_id.company_currency_id')
    amount_eur = fields.Float('Amount EUR')
    amount_tnd = fields.Float('Amount TND')
        
      
    def init(self, cr):
        '''sem1 = datetime.date(datetime.date.today().year, 1, 1)
        sem2 = datetime.date(datetime.date.today().year, 6, 1)
        if datetime.date.today() >= sem1 and datetime.date.today() <= sem2:
            date_s=sem1
        else: 
            date_s=sem2'''
        
        tools.drop_view_if_exists(cr, 'report_transit_all')
        cr.execute(
            "CREATE OR REPLACE view report_transit_all AS ( "+
                "SELECT min(k.picking) as id, "+ 
                        "k.picking as picking_id, "+ 
                        "k.price  as amount_eur, "+ 
                        "k.price * k.sale_rate as amount_tnd,  "+ 
                        "s.invoice_id  as invoice_id, "+ 
                        "s.partner_id  as partner_id, "+  
                        "TO_CHAR(s.date_done , 'YYYY-MM-DD')  as date_done, "+ 
                        "TO_CHAR((s.date_done + INTERVAL '6 MONTH'), 'YYYY-MM-DD') as date "+
                "FROM "+
                    "(SELECT h.picking, h.price, h.sale_rate  "+
                    "FROM  "+
                        "(SELECT t.picking, COALESCE(SUM(t.sale_amount),0)- COALESCE(SUM(t.refund_amount),0) AS price, t.sale_rate "+
                        "FROM "+
                            "(SELECT m.id, s.id as picking, a.sale_rate,"+
                            "Round(( l.price_unit - (l.price_unit * l.discount ) / 100 ) * m.product_confirmed_qty, 3) as sale_amount, "+
                            "Round(( m1.price_unit - (m1.price_unit * m1.discount ) / 100 ) * m1.product_confirmed_qty, 3) as refund_amount "+                        
                                "FROM   stock_picking s, stock_picking_type t,  procurement_order o, sale_order_line l,account_invoice a, "+
                                               "stock_move m LEFT JOIN  (SELECT m.id as id, m.origin_returned_move_id, l.price_unit, m.product_confirmed_qty, l.discount "+
                                                        "FROM   stock_picking s, procurement_order o, sale_order_line l, "+
                                                               "stock_move m "+
                                                        "WHERE   s.type_declaration = 'fin_mois' "+
                                                            "AND s.state = 'done' "+
                                                            "AND m.picking_id = s.id "+
                                                            "AND s.date_done >= CASE "+
                                                                                    "when current_date >= TO_CHAR(current_date, 'yyyy-01-01')::date and current_date <= TO_CHAR(current_date, 'yyyy-03-31')::date THEN TO_CHAR(current_date, 'yyyy-01-01')::date "+
                                                                                    "when current_date >= TO_CHAR(current_date, 'yyyy-04-01')::date and current_date <= TO_CHAR(current_date, 'yyyy-06-30')::date THEN TO_CHAR(current_date, 'yyyy-04-01')::date "+ 
                                                                                    "when current_date >= TO_CHAR(current_date, 'yyyy-07-01')::date and current_date <= TO_CHAR(current_date, 'yyyy-09-30')::date THEN TO_CHAR(current_date, 'yyyy-07-01')::date "+
                                                                                    "when current_date >= TO_CHAR(current_date, 'yyyy-10-01')::date and current_date <= TO_CHAR(current_date, 'yyyy-12-31')::date THEN TO_CHAR(current_date, 'yyyy-10-01')::date  "+
                                                                                    "ELSE TO_CHAR(current_date, 'yyyy-01-01')::date "+
                                                                                "END  "+
                                                            "AND s.NAME LIKE '%R%' "+
                                                            "AND o.id=m.procurement_id "+
                                                            "AND l.id=o.sale_line_id )m1 on m1.origin_returned_move_id=m.id "+
                
                                "WHERE   s.type_declaration = 'fin_mois' "+
                                    "AND s.state = 'done' "+
                                    "AND s.picking_type_id=t.id "+
                                    "AND t.code ='outgoing' "+
                                    "AND m.picking_id = s.id "+
                                    "AND a.id = s.invoice_id "+
                                    "AND a.sale_declaration_id IS NULL "+
                                    "AND s.date_done >= CASE "+
                                                            "when current_date >= TO_CHAR(current_date, 'yyyy-01-01')::date and current_date <= TO_CHAR(current_date, 'yyyy-03-31')::date THEN TO_CHAR(current_date, 'yyyy-01-01')::date "+
                                                            "when current_date >= TO_CHAR(current_date, 'yyyy-04-01')::date and current_date <= TO_CHAR(current_date, 'yyyy-06-30')::date THEN TO_CHAR(current_date, 'yyyy-04-01')::date "+
                                                            "when current_date >= TO_CHAR(current_date, 'yyyy-07-01')::date and current_date <= TO_CHAR(current_date, 'yyyy-09-30')::date THEN TO_CHAR(current_date, 'yyyy-07-01')::date "+
                                                            "when current_date >= TO_CHAR(current_date, 'yyyy-10-01')::date and current_date <= TO_CHAR(current_date, 'yyyy-12-31')::date THEN TO_CHAR(current_date, 'yyyy-10-01')::date "+
                                                            "ELSE TO_CHAR(current_date, 'yyyy-01-01')::date "+
                                                        "END  "+
                                    "AND o.id=m.procurement_id "+
                                    "AND l.id=o.sale_line_id "+
                
                                "ORDER BY s.id) t "+
                        "GROUP BY t.picking, t.sale_rate) h "+
                
                    "WHERE h.price > 0 ) k, stock_picking s "+
                "WHERE k.picking=s.id "+
                "GROUP BY k.picking, k.price, s.invoice_id, s.partner_id, s.date_done, k.sale_rate )"
                
        )


class report_transit_first(models.Model):
    _name = "report.transit.first"
    _auto = False
    
    date = fields.Date('Date', readonly=True)
    date_done = fields.Date('Date Transfert', readonly=True)
    date_deb = fields.Date('Date DEB', readonly=True)
    date_fin = fields.Date('Date FIN', readonly=True)
    partner_id = fields.Many2one('res.partner')
    resident = fields.Selection('Resident', related='partner_id.resident')   
    picking_id = fields.Many2one('stock.picking')
    invoice_id = fields.Many2one('account.invoice')
    currency_id=fields.Many2one ('res.currency' , related='invoice_id.currency_id')
    company_currency_id=fields.Many2one ('res.currency', related='invoice_id.company_currency_id')
    amount_eur = fields.Float('Amount EUR')
    amount_tnd = fields.Float('Amount TND')
        
      
    def init(self, cr):
        starting_day_of_current_year = datetime.datetime.now().date().replace(month=1, day=1)    
        ending_day_of_current_year = datetime.datetime.now().date().replace(month=12, day=31)     
        current_date=datetime.datetime.now().date()
        
        tools.drop_view_if_exists(cr, 'report_transit_first')
        cr.execute(
            "CREATE OR REPLACE view report_transit_first AS ( "+
                "SELECT min(k.id) as id, min(k.id) as picking_id, h.amount_eur as amount_eur, round(h.amount_eur*k.sale_rate,3) as amount_tnd, h.partner_id as partner_id, k.invoice_id as invoice_id, k.date_done as date_done, h.date as date, " +
                "TO_CHAR(k.date_done::date, 'yyyy-mm-01') as date_deb, (date_trunc('month', current_date)::date + interval '1 month' - interval '1 day')::date as date_fin  " +
                "FROM ( " +
                    "SELECT p.partner_id, SUM(p.amount_eur) as amount_eur, MIN(p.date) as date " +
                    "FROM ( " +
                        "SELECT min(k.picking) as id,   " +
                                    "k.picking as picking_id, " +  
                                    "k.price  as amount_eur,   " +
                                    "s.invoice_id  as invoice_id, " +  
                                    "s.partner_id  as partner_id,  " +  
                                    "TO_CHAR(s.date_done , 'YYYY-MM-DD')  as date_done,   " +
                                    "TO_CHAR((s.date_done + INTERVAL '6 MONTH'), 'YYYY-MM-DD') as date  " +
                        "FROM  " +
                            "(SELECT h.picking, h.price   " +
                            "FROM   " +
                            "(SELECT t.picking, COALESCE(SUM(t.sale_amount),0) - COALESCE(SUM(t.refund_amount),0) AS price  " +
                            "FROM  " +
                                "(SELECT m.id, s.id as picking, a.sale_rate, " +
                                "Round(( l.price_unit - (l.price_unit * l.discount ) / 100 ) * m.product_confirmed_qty, 3) as sale_amount,  " +
                                "Round(( m1.price_unit - (m1.price_unit * m1.discount ) / 100 ) * m1.product_confirmed_qty, 3) as refund_amount " +                          
                                "FROM   stock_picking s, stock_picking_type t,  procurement_order o, sale_order_line l,account_invoice a,  " +
                                           "stock_move m LEFT JOIN  (SELECT m.id as id, m.origin_returned_move_id, l.price_unit, m.product_confirmed_qty, l.discount  " +
                                            "FROM   stock_picking s, procurement_order o, sale_order_line l,  " +
                                                   "stock_move m  " +
                                            "WHERE   s.type_declaration = 'fin_mois'  " +
                                                "AND s.state = 'done'  " +
                                                "AND m.picking_id = s.id  " +
                                                "AND s.date_done >= '"+ str(starting_day_of_current_year) + "' "+
                                                "AND s.NAME LIKE '%R%'  " +
                                                "AND o.id=m.procurement_id  " +
                                                "AND l.id=o.sale_line_id )m1 on m1.origin_returned_move_id=m.id  " +
                        
                                "WHERE   s.type_declaration = 'fin_mois' " + 
                                    "AND s.state = 'done'  " +
                                    "AND s.picking_type_id=t.id  " +
                                    "AND t.code ='outgoing'  " +
                                    "AND m.picking_id = s.id  " +
                                    "AND a.id = s.invoice_id  " +
                                    "AND a.sale_declaration_id IS NULL  " +
                                    "AND s.date_done >='"+ str(starting_day_of_current_year) + "' "+
                                    "AND o.id=m.procurement_id  " +
                                    "AND l.id=o.sale_line_id    " +                   
                                "ORDER BY s.id) t  " +
                            "GROUP BY t.picking, t.sale_rate) h   " +                   
                            "WHERE h.price > 0 ) k, stock_picking s  " +
                        "WHERE k.picking=s.id  " +
                        "GROUP BY k.picking, k.price, s.invoice_id, s.partner_id, s.date_done )p " +
                    "GROUP BY p.partner_id) h, " + 
                    "( " +
                    "SELECT min(k.picking) as id,  " + 
                            "k.picking as picking_id,  " + 
                            "k.price  as amount_eur,   " +
                            "k.sale_rate , "+ 
                            "s.invoice_id  as invoice_id,   " +
                            "s.partner_id  as partner_id,  " +  
                            "TO_CHAR(s.date_done , 'YYYY-MM-DD')  as date_done,  " + 
                            "TO_CHAR((s.date_done + INTERVAL '6 MONTH'), 'YYYY-MM-DD') as date  " +
                        "FROM  " +
                            "(SELECT h.picking, h.price, h.sale_rate  " +
                            "FROM   " +
                            "(SELECT t.picking, COALESCE(SUM(t.sale_amount),0) - COALESCE(SUM(t.refund_amount),0) AS price, t.sale_rate  " +
                            "FROM " + 
                                "(SELECT m.id, s.id as picking, a.sale_rate,  " +
                                "Round(( l.price_unit - (l.price_unit * l.discount ) / 100 ) * m.product_confirmed_qty, 3) as sale_amount, " + 
                                "Round(( m1.price_unit - (m1.price_unit * m1.discount ) / 100 ) * m1.product_confirmed_qty, 3) as refund_amount  " +                      
                                "FROM   stock_picking s, stock_picking_type t,  procurement_order o, sale_order_line l,account_invoice a,  " +
                                           "stock_move m LEFT JOIN  (SELECT m.id as id, m.origin_returned_move_id, l.price_unit, m.product_confirmed_qty, l.discount  " +
                                            "FROM   stock_picking s, procurement_order o, sale_order_line l,  " +
                                                   "stock_move m  " +
                                            "WHERE   s.type_declaration = 'fin_mois'  " +
                                                "AND s.state = 'done'  " +
                                                "AND m.picking_id = s.id  " +
                                                "AND s.date_done >= '"+ str(starting_day_of_current_year) + "' "+
                                                "AND s.NAME LIKE '%R%'  " +
                                                "AND o.id=m.procurement_id " + 
                                                "AND l.id=o.sale_line_id )m1 on m1.origin_returned_move_id=m.id " +                        
                                "WHERE   s.type_declaration = 'fin_mois'  " +
                                    "AND s.state = 'done'  " +
                                    "AND s.picking_type_id=t.id  " +
                                    "AND t.code ='outgoing' " + 
                                    "AND m.picking_id = s.id  " +
                                    "AND a.id = s.invoice_id " + 
                                    "AND a.sale_declaration_id IS NULL " + 
                                    "AND s.date_done >= '"+ str(starting_day_of_current_year) + "' "+
                                    "AND o.id=m.procurement_id " + 
                                    "AND l.id=o.sale_line_id " +                     
                                "ORDER BY s.id) t " + 
                            "GROUP BY t.picking, t.sale_rate) h " +                    
                            "WHERE h.price > 0 ) k, stock_picking s " + 
                        "WHERE k.picking=s.id " + 
                        "GROUP BY k.picking, k.price, s.invoice_id, s.partner_id, s.date_done, k.sale_rate )k " +
                "WHERE k.partner_id=h.partner_id and k.date=h.date " +
                "GROUP BY   h.partner_id, h.amount_eur, h.date, k.date_done, k.invoice_id, k.sale_rate )"
                
        )


    
    @api.multi
    def print_report(self):  
        starting_day_of_current_year = datetime.datetime.now().date().replace(month=1, day=1)    
        ending_day_of_current_year = datetime.datetime.now().date().replace(month=12, day=31)     
        current_date=datetime.datetime.now().date()
        context = {}
        data = {}
        data['ids'] =  []
        data['model'] = context.get('active_model', 'ir.ui.menu')
        #_logger.info("form: %s", self.read(cr, uid, ids, ['date_from','date_to','partner_id'], context=context))
        #_logger.info("form: %s", self.read(cr, uid, ids, ['date_from','date_to','partner_id'], context=context)[0])
        data['form'] = {'date_from': str(self.date_deb), 'partner_id': (self.partner_id.id, self.partner_id.name), 'id': None, 'date_to': str(self.date_fin)}
        _logger.info('print_report: %s', data)
        #print_report: {'model': 'ir.ui.menu', 'ids': [], 'form': {'model': 'ir.ui.menu', 'ids': [], 'form': {'date_from': '2021-01-01', 'partner_id': (865, u'MARTEK SARL'), 'id': 16, 'date_to': '2021-06-30'}}}
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'transit_listbls.report_listbls',
            'datas': data,
        } 
        #return self.env['report'].get_action(self,'mrp_production_scale.report_opbarcode')
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
