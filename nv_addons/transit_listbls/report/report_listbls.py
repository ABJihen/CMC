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

import time
from openerp.osv import osv
from openerp.report import report_sxw
from openerp.tools.translate import _
from openerp.tools import amount_to_text
from openerp.tools.amount_to_text import amount_to_text_fr
import logging
_logger = logging.getLogger(__name__)

class listbls_partner(report_sxw.rml_parse):
           
    def __init__(self, cr, uid, name, context):
        super(listbls_partner, self).__init__(cr, uid, name, context=context)
        self.localcontext.update( {
            
            'get_start_date':self._get_start_date,
            'get_end_date':self._get_end_date,
            'get_partner':self._get_partner,
            'get_resident':self._get_resident,
            'get_state':self._get_state,
            'partner': self._partner,
            'get_lines_bls': self._get_lines_bls,
            'get_total_bls': self._get_total_bls,
            #'get_partner_data':self._get_partner_data,
           
            'amount_to_text_fr':amount_to_text_fr,
        })

    def _get_start_date(self, data):
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''

    def _get_end_date(self, data):
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''   
    
    def _get_partner(self, data):
        if data.get('form', False) and data['form'].get('partner_id', False):
            return data['form']['partner_id'][0]
        return '' 
    
    def _get_resident(self, data):
        if data.get('form', False) and data['form'].get('resident', False):
            return data['form']['resident']
        return 'N' 
    
    def _get_state(self, data):
        if data.get('form', False) and data['form'].get('state_id', False):
            return data['form']['state_id'][0]
        return '' 
    
    
    '''def _get_partner_data(self, data):
        if self._get_partner(data) !='':
            sqlstr="""
                    SELECT res_partner.name,res_country_state.name,res_partner.resident, res_partner.customs_code
                    FROM res_partner, res_country_state     
                    WHERE res_partner.id= %s
                    AND res_country_state.id=res_partner.state_id
                                  
            """
            self.cr.execute(sqlstr, (self._get_partner(data),))
        res = self.cr.fetchone()
        return res '''
    
    def _partner(self, data):
        partner=self._get_partner(data)
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        resident=self._get_resident(data)
        state=self._get_state(data)
        if partner !='':
            sqlstr="""
                    select res_partner.name,res_country_state.name,res_partner.resident,res_partner.id, res_partner.customs_code
                    from account_invoice, res_partner
                    left join res_country_state on (res_country_state.id=res_partner.state_id)      
                    where account_invoice.partner_id = res_partner.id
                    and res_partner.id= %s
                    
                    and account_invoice.transit_titre_id IS NULL
                    and account_invoice.id in (select distinct(stock_picking.invoice_id)
                                                from stock_picking, account_invoice
                                                where stock_picking.type_declaration='fin_mois'
                                                and stock_picking.invoice_id= account_invoice.id
                                                and account_invoice.date_invoice>= %s 
                                                and account_invoice.date_invoice<= %s
                                                and account_invoice.type in ('out_invoice', 'out_refund')
                                                and (account_invoice.state='open' or account_invoice.state='paid'))
                    group by res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                    order by res_partner.name              
            """
            self.cr.execute(sqlstr, (partner, start_date, end_date, ))
        else:
            if resident !='' and state=='':
                sqlstr="""
                    select res_partner.name,res_country_state.name,res_partner.resident,res_partner.id, res_partner.customs_code
                    from account_invoice,res_partner
                    left join res_country_state on (res_country_state.id=res_partner.state_id)      
                    where account_invoice.partner_id = res_partner.id
                    and res_partner.resident = %s
                    
                    and account_invoice.transit_titre_id IS NULL
                    and account_invoice.id in (select distinct(stock_picking.invoice_id)
                                                from stock_picking, account_invoice
                                                where stock_picking.type_declaration='fin_mois'
                                                and stock_picking.invoice_id= account_invoice.id
                                                and account_invoice.date_invoice>= %s 
                                                and account_invoice.date_invoice<= %s
                                                and account_invoice.type in ('out_invoice', 'out_refund')
                                                and (account_invoice.state='open' or account_invoice.state='paid'))
                    group by res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                    order by res_partner.name              
                """
                self.cr.execute(sqlstr, (resident, start_date, end_date, ))
            else:
                if resident !='' and state!='':
                    sqlstr="""
                        select res_partner.name,res_country_state.name,res_partner.resident,res_partner.id, res_partner.customs_code
                        from account_invoice,res_partner
                        left join res_country_state on (res_country_state.id=res_partner.state_id)      
                        where account_invoice.partner_id = res_partner.id
                        and res_partner.resident = %s
                        and res_partner.state_id = %s
                        and account_invoice.transit_titre_id IS NULL
                        and account_invoice.id in (select distinct(stock_picking.invoice_id)
                                                    from stock_picking, account_invoice
                                                    where stock_picking.type_declaration='fin_mois'
                                                    and stock_picking.invoice_id= account_invoice.id
                                                    and account_invoice.date_invoice>= %s 
                                                    and account_invoice.date_invoice<= %s
                                                    and account_invoice.type in ('out_invoice', 'out_refund')
                                                    and (account_invoice.state='open' or account_invoice.state='paid'))
                        group by res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                        order by res_partner.name              
                    """
                    self.cr.execute(sqlstr, (resident,state, start_date, end_date, ))
                else:
                    if resident =='' and state!='':
                        sqlstr="""
                            select res_partner.name,res_country_state.name,res_partner.resident,res_partner.id, res_partner.customs_code
                            from account_invoice,res_partner
                            left join res_country_state on (res_country_state.id=res_partner.state_id)      
                            where account_invoice.partner_id = res_partner.id
                            and res_partner.state_id = %s
                            and account_invoice.transit_titre_id IS NULL
                            and account_invoice.id in (select distinct(stock_picking.invoice_id)
                                                        from stock_picking, account_invoice
                                                        where stock_picking.type_declaration='fin_mois'
                                                        and stock_picking.invoice_id= account_invoice.id
                                                        and account_invoice.date_invoice>= %s 
                                                        and account_invoice.date_invoice<= %s
                                                        and account_invoice.type in ('out_invoice', 'out_refund')
                                                        and (account_invoice.state='open' or account_invoice.state='paid'))
                            group by res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                            order by res_partner.name              
                        """
                        self.cr.execute(sqlstr, (state, start_date, end_date, ))
                    else:            
                        sqlstr="""
                                select res_partner.name,res_country_state.name,res_partner.resident,res_partner.id, res_partner.customs_code
                                from account_invoice,res_partner
                                left join res_country_state on (res_country_state.id=res_partner.state_id)      
                                where account_invoice.partner_id = res_partner.id
                                and account_invoice.transit_titre_id IS NULL
                                and account_invoice.id in (select distinct(stock_picking.invoice_id)
                                                            from stock_picking, account_invoice
                                                            where stock_picking.type_declaration='fin_mois'
                                                            and stock_picking.invoice_id= account_invoice.id
                                                            and account_invoice.date_invoice>= %s 
                                                            and account_invoice.date_invoice<= %s
                                                            and account_invoice.type in ('out_invoice', 'out_refund')
                                                            and (account_invoice.state='open' or account_invoice.state='paid'))
                                group by res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                                order by res_partner.name              
                        """
                        self.cr.execute(sqlstr, (start_date, end_date, ))
        res = self.cr.fetchall()
        return res
       
    def _get_lines_bls(self, data, var): 
        
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        sqlstr=("SELECT t.id,s.name,TO_CHAR(s.date_done, 'MM/DD/YYYY'), " +
                       "Sum(t.price) - Sum(t.return_price) AS teur, " +
                       "Round(Sum((t.price*t.sale_rate) - (t.return_price*t.return_rate)),3) AS ttnd " +
                           
                "FROM " +
                   "(SELECT s.id, s.NAME,  Round(( o.price_unit - (o.price_unit * o.discount ) / 100 ) * m.product_qty, 3) AS price, " +
                    "a.sale_rate, s.partner_id, " +
                    "case when m.id in (SELECT m.origin_returned_move_id " +
                                        "FROM   stock_picking s, stock_move m, account_invoice a " +
                                        "WHERE  s.partner_id = " + str(var) + 
                                        "AND s.type_declaration = 'fin_mois' " +
                                        "AND s.state = 'done' " +
                                        "AND m.picking_id = s.id " +
                                        "AND a.id = s.invoice_id " +
                						"AND a.date_invoice >= '" + str(start_date) +"' " +
										"AND a.date_invoice <= '" + str(end_date) +"' " +
                                        "AND (s.NAME LIKE '%R%' OR s.NAME LIKE '%ret%')) then (SELECT Round(SUM(( o1.price_unit - ( o1.price_unit * o1.discount ) / 100 ) * m1.product_qty), 3) " + 
                                                                        "FROM stock_move m1,  procurement_order p1,sale_order_line o1  " +
                                                                        "WHERE m1.origin_returned_move_id= m.id " +
                                                                        "AND m1.procurement_id = p1.id " +
                                                                        "AND p1.sale_line_id = o1.id " +
                                                                        "AND m1.state='done') " +
                                                                "else 0  end as return_price ," +

                    "case when m.id in (SELECT m.origin_returned_move_id " +  
                                                "FROM   stock_picking s, stock_move m, account_invoice a  " + 
                                                "WHERE  s.partner_id =   " + str(var) +
                                                "AND s.type_declaration = 'fin_mois'  " +
                                                "AND s.state = 'done'  " +
                                                "AND m.picking_id = s.id  " +
                                                "AND a.id = s.invoice_id  " +
                                                "AND a.date_invoice >= '" + str(start_date) +"' " +
                                                "AND a.date_invoice <= '" + str(end_date) +"' " +
                                                "AND (s.NAME LIKE '%R%' OR s.NAME LIKE '%ret%')) then (SELECT DISTINCT a1.sale_rate  " +
                                                                            "FROM stock_move m1,  procurement_order p1,sale_order_line o1 , stock_picking s1 , account_invoice a1 " + 
                                                                            "WHERE m1.origin_returned_move_id= m.id  " +
                                                                            "AND m1.procurement_id = p1.id  " +
                                                                            "AND s1.type_declaration = 'fin_mois'   " +
                                                                            "AND m1.picking_id=s1.id " +
                                                                            "AND s1.invoice_id=a1.id " +
                                                                            "AND p1.sale_line_id = o1.id   " +
                                                                            "AND m1.state='done'   " +
                                                                            "AND m1.invoice_state='invoiced') " +  
                                                                "else 0  end as return_rate " +
                    "FROM   stock_picking s, stock_move m, account_invoice a,procurement_order p, sale_order_line o " +
                    "WHERE  s.partner_id = " + str(var) +
                    "AND s.type_declaration = 'fin_mois' " +
                    "AND s.state = 'done' " +
                	"AND  m.state= 'done' " +
                    "AND m.picking_id = s.id " +
                    "AND a.id = s.invoice_id " +
                    "AND a.transit_titre_id IS NULL " +
                    "AND a.date_invoice >= '" + str(start_date) +"' " +
                    "AND a.date_invoice <= '" + str(end_date) +"' " +
                    "AND (s.NAME NOT LIKE '%R%' AND s.NAME NOT LIKE '%ret%') " +
                    "AND m.procurement_id = p.id " +
                    "AND p.sale_line_id = o.id " +
                    ") t," +
                    "stock_picking s " +
                "WHERE s.id=t.id    " +           
                "GROUP BY t.id,s.name,s.date_done " +
                "ORDER BY s.date_done")
        #_logger.info('SQL: %s', sqlstr )
        self.cr.execute(sqlstr)
        
        #self.cr.execute(sqlstr)
        res = self.cr.fetchall()
        
        return res
        
        
    def _get_total_bls(self, data, var): 

        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        
        sqlstr=("SELECT SUM(h.teur), SUM(h.ttnd) " +
                "FROM( " +      
                    "SELECT t.id,s.name,TO_CHAR(s.date_done, 'MM/DD/YYYY'), " +
                           "Sum(t.price - t.return_price) AS teur, " +
                           "Round(Sum((t.price*t.sale_rate) - (t.return_price*t.return_rate)),3) AS ttnd " +
                              
                    "FROM " +
                       "(SELECT s.id, s.NAME,  Round(( o.price_unit - (o.price_unit * o.discount ) / 100 ) * m.product_qty, 3) AS price, " +
                        "a.sale_rate, s.partner_id, " +
                        "case when m.id in (SELECT m.origin_returned_move_id " +
                                            "FROM   stock_picking s, stock_move m, account_invoice a " +
                                            "WHERE  s.partner_id = " + str(var) + 
                                            "AND s.type_declaration = 'fin_mois' " +
                                            "AND s.state = 'done' " +
                                            "AND m.picking_id = s.id " +
                                            "AND a.id = s.invoice_id " +
                							"AND a.date_invoice >= '" + str(start_date) +"' " +
											"AND a.date_invoice <= '" + str(end_date) +"' " +
                                            "AND (s.NAME LIKE '%R%' OR s.NAME LIKE '%ret%')) then (SELECT Round(SUM(( o1.price_unit - ( o1.price_unit * o1.discount ) / 100 ) * m1.product_qty), 3) " + 
                                                                            "FROM stock_move m1,  procurement_order p1,sale_order_line o1  " +
                                                                            "WHERE m1.origin_returned_move_id= m.id " +
                                                                            "AND m1.procurement_id = p1.id " +
                                                                            "AND m1.state='done' " +
                                                                           "AND p1.sale_line_id = o1.id " +
                                                                        	"AND m1.state='done') " +
                                                                    "else 0  end as return_price ," +

                    "case when m.id in (SELECT m.origin_returned_move_id " +  
                                                "FROM   stock_picking s, stock_move m, account_invoice a  " + 
                                                "WHERE  s.partner_id =   " + str(var) +
                                                "AND s.type_declaration = 'fin_mois'  " +
                                                "AND s.state = 'done'  " +
                                                "AND m.picking_id = s.id  " +
                                                "AND a.id = s.invoice_id  " +
                                                "AND a.date_invoice >= '" + str(start_date) +"' " +
                                                "AND a.date_invoice <= '" + str(end_date) +"' " +
                                                "AND (s.NAME LIKE '%R%' OR s.NAME LIKE '%ret%')) then (SELECT DISTINCT a1.sale_rate  " +
                                                                            "FROM stock_move m1,  procurement_order p1,sale_order_line o1 , stock_picking s1 , account_invoice a1 " + 
                                                                            "WHERE m1.origin_returned_move_id= m.id  " +
                                                                            "AND m1.procurement_id = p1.id  " +
                                                                            "AND s1.type_declaration = 'fin_mois'   " +
                                                                            "AND m1.picking_id=s1.id " +
                                                                            "AND s1.invoice_id=a1.id " +
                                                                            "AND p1.sale_line_id = o1.id   " +
                                                                            "AND m1.state='done'   " +
                                                                            "AND m1.invoice_state='invoiced') " +  
                                                                "else 0  end as return_rate " +
                    "FROM   stock_picking s, stock_move m, account_invoice a,procurement_order p, sale_order_line o " +
                        "WHERE  s.partner_id = " + str(var) +
                        "AND s.type_declaration = 'fin_mois' " +
                        "AND s.state = 'done' " +
                		"AND  m.state= 'done' " +
                        "AND m.picking_id = s.id " +
                        "AND a.id = s.invoice_id " +
                    "AND a.transit_titre_id IS NULL " +
                        "AND a.date_invoice >= '" + str(start_date) +"' " +
                        "AND a.date_invoice <= '" + str(end_date) +"' " +
                        "AND (s.NAME NOT LIKE '%R%' AND s.NAME NOT LIKE '%ret%') " +
                        "AND m.procurement_id = p.id " +
                        "AND p.sale_line_id = o.id " +
                        ") t," +
                        "stock_picking s " +
                    "WHERE s.id=t.id    " +           
                    "GROUP BY t.id,s.name,s.date_done ) h; ")

                  
        
        #_logger.info('SQL: %s', sqlstr)
        self.cr.execute(sqlstr)
        res = self.cr.fetchone()
        #_logger.info('RES: %s', res[0])
        return res

    
    
          
        
class report_listbls(osv.AbstractModel):
    _name = 'report.transit_listbls.report_listbls'
    _inherit = 'report.abstract_report'
    _template = 'transit_listbls.report_listbls'
    _wrapped_report_class = listbls_partner
  