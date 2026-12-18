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

class facture_globale_partner(report_sxw.rml_parse):
           
    def __init__(self, cr, uid, name, context):
        super(facture_globale_partner, self).__init__(cr, uid, name, context=context)
        self.localcontext.update( {
            'lines_partner': self._lines_partner,
            'partner': self._partner,
            'get_start_date':self._get_start_date,
            'get_end_date':self._get_end_date,
            'get_partner':self._get_partner,
            'get_resident':self._get_resident,
            'get_state':self._get_state,
            'total_eur': self.total_eur,
            'total_tnd': self.total_tnd,
            'total_remise':self.total_remise,
            'amount_to_text_fr':amount_to_text_fr,
            'nb_colis':self.nb_colis,
            'poids':self.poids,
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
        return '' 
    
    def _get_state(self, data):
        if data.get('form', False) and data['form'].get('state_id', False):
            return data['form']['state_id'][0]
        return '' 
                
    def _partner(self, data):
        if self._get_partner(data) !='':
            sqlstr="""
                    SELECT res_partner.name,res_country_state.name,res_partner.resident,res_partner.id
                    FROM account_invoice, res_partner
                    LEFT JOIN res_country_state ON (res_country_state.id=res_partner.state_id)      
                    WHERE account_invoice.partner_id = res_partner.id
                    AND res_partner.id= %s
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id)
                                                FROM stock_picking, account_invoice
                                                WHERE stock_picking.type_declaration='fin_mois'
                                                AND stock_picking.invoice_id= account_invoice.id
                                                AND account_invoice.date_invoice>= %s 
                                                AND account_invoice.date_invoice<= %s
                                                AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                AND (account_invoice.state='open' OR account_invoice.state='paid'))
                    GROUP BY res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                    ORDER BY res_partner.name              
            """
            self.cr.execute(sqlstr, (self._get_partner(data), self._get_start_date(data), self._get_end_date(data), ))
        else:
            if self._get_resident(data) !='' and self._get_state(data)=='':
                sqlstr="""
                    SELECT res_partner.name,res_country_state.name,res_partner.resident,res_partner.id
                    FROM account_invoice,res_partner
                    LEFT JOIN res_country_state ON (res_country_state.id=res_partner.state_id)      
                    WHERE account_invoice.partner_id = res_partner.id
                    AND res_partner.resident = %s
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice.id IN (SELECT distinct(stock_picking.invoice_id)
                                                FROM stock_picking, account_invoice
                                                WHERE stock_picking.type_declaration='fin_mois'
                                                AND stock_picking.invoice_id= account_invoice.id
                                                AND account_invoice.date_invoice>= %s 
                                                AND account_invoice.date_invoice<= %s
                                                AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                AND (account_invoice.state='open' OR account_invoice.state='paid'))
                    GROUP BY res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                    ORDER BY res_partner.name              
                """
                self.cr.execute(sqlstr, (self._get_resident(data), self._get_start_date(data), self._get_end_date(data), ))
            else:
                if self._get_resident(data) !='' and self._get_state(data)!='':
                    sqlstr="""
                        SELECT res_partner.name,res_country_state.name,res_partner.resident,res_partner.id
                        FROM account_invoice,res_partner
                        LEFT JOIN res_country_state ON (res_country_state.id=res_partner.state_id)      
                        WHERE account_invoice.partner_id = res_partner.id
                        AND res_partner.resident = %s
                        AND res_partner.state_id = %s
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id)
                                                    FROM stock_picking, account_invoice
                                                    WHERE stock_picking.type_declaration='fin_mois'
                                                    AND stock_picking.invoice_id= account_invoice.id
                                                    AND account_invoice.date_invoice>= %s 
                                                    AND account_invoice.date_invoice<= %s
                                                    AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid'))
                        GROUP BY res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                        ORDER BY res_partner.name              
                    """
                    self.cr.execute(sqlstr, (self._get_resident(data),self._get_state(data), self._get_start_date(data), self._get_end_date(data), ))
                else:
                    if self._get_resident(data) =='' and self._get_state(data)!='':
                        sqlstr="""
                            SELECT res_partner.name,res_country_state.name,res_partner.resident,res_partner.id
                            FROM account_invoice,res_partner
                            LEFT JOIN res_country_state ON (res_country_state.id=res_partner.state_id)      
                            WHERE account_invoice.partner_id = res_partner.id
                            AND res_partner.state_id = %s
                            AND account_invoice.transit_titre_id IS NULL
                            AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id)
                                                        FROM stock_picking, account_invoice
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s 
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid'))
                            GROUP BY res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                            ORDER BY res_partner.name              
                        """
                        self.cr.execute(sqlstr, (self._get_state(data), self._get_start_date(data), self._get_end_date(data), ))
                    else:            
                        sqlstr="""
                                SELECT res_partner.name,res_country_state.name,res_partner.resident,res_partner.id
                                FROM account_invoice,res_partner
                                LEFT JOIN res_country_state ON (res_country_state.id=res_partner.state_id)      
                                WHERE account_invoice.partner_id = res_partner.id
                                AND account_invoice.transit_titre_id IS NULL
                                AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id)
                                                                  FROM stock_picking, account_invoice
                                                                  WHERE stock_picking.type_declaration='fin_mois'
                                                                  AND stock_picking.invoice_id= account_invoice.id
                                                                  AND account_invoice.date_invoice>= %s 
                                                                  AND account_invoice.date_invoice<= %s
                                                                  AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                                  AND (account_invoice.state='open' OR account_invoice.state='paid'))
                                GROUP BY res_partner.name,res_partner.resident,res_country_state.name,res_partner.id
                                ORDER BY res_partner.name              
                        """
                        self.cr.execute(sqlstr, (self._get_start_date(data), self._get_end_date(data), ))
        res = self.cr.fetchall()
        return res
        
    def _lines_partner(self, data, var): 
        sqlstr="""SELECT res_partner.name,
                         SUM(case when account_invoice.type = 'out_invoice' then account_invoice_line.quantity else (-1*account_invoice_line.quantity) end),
                         product_category.name,
                         code_ngp.name,
                         product_template.code_ngp,
                         SUM(case when account_invoice.type = 'out_invoice' then account_invoice_line.price_subtotal else (-1*account_invoice_line.price_subtotal) end),
                         SUM(case when account_invoice.type = 'out_invoice' then account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total) else (-1*account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total)) end),
                         product_category.colis,
                         product_category.poids
                    FROM account_invoice,
                         res_partner,
                         account_invoice_line,
                         product_product,
                         product_template,
                         product_category                        
                   LEFT JOIN code_ngp ON (code_ngp.categ_id=product_category.id)                   
                   WHERE account_invoice.partner_id = res_partner.id
                         AND account_invoice.transit_titre_id IS NULL
                         and account_invoice_line.product_id = product_product.id 
                         and product_product.product_tmpl_id = product_template.id
                         and product_template.categ_id = product_category.id
                         and res_partner.name = %s
                         and account_invoice.id = account_invoice_line.invoice_id
                         and account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id)
                                                         FROM stock_picking, account_invoice
                                                         WHERE stock_picking.type_declaration='fin_mois'
                                                         AND stock_picking.invoice_id= account_invoice.id
                                                         AND account_invoice.date_invoice>= %s 
                                                         AND account_invoice.date_invoice<= %s
                                                         AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                         AND (account_invoice.state='open' or account_invoice.state='paid'))
                        AND account_invoice_line.id IN (SELECT DISTINCT(stock_move.invoice_line_id)
                                                               FROM stock_move, account_invoice_line, stock_picking
                                                               WHERE stock_picking.type_declaration='fin_mois'
                                                               AND stock_picking.invoice_id= account_invoice.id
                                                               AND account_invoice.date_invoice>= %s 
                                                               AND account_invoice.date_invoice<= %s
                                                               AND account_invoice.type IN ('out_invoice','out_refund')
                                                               AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                               AND stock_move.picking_id=stock_picking.id
                                                               AND stock_move.invoice_line_id=account_invoice_line.id) 
		  GROUP BY res_partner.name,
			   product_category.name,
			   product_template.code_ngp,
			   code_ngp.name,
			   product_category.colis,
			   product_category.poids
		  ORDER BY product_template.code_ngp 
				  
	"""
        self.cr.execute(sqlstr, (var, self._get_start_date(data), self._get_end_date(data), self._get_start_date(data), self._get_end_date(data), ))
        res = self.cr.fetchall()
        return res
        
    def total_eur(self, data, var): 
        sqlstr="""SELECT SUM(case when account_invoice.type = 'out_invoice' then account_invoice_line.price_subtotal else (-1*account_invoice_line.price_subtotal) end)
                    FROM account_invoice,account_invoice_line, res_partner 
                   	WHERE account_invoice.partner_id = res_partner.id 
                         AND res_partner.name = %s
                         AND account_invoice.id = account_invoice_line.invoice_id
                         AND account_invoice.transit_titre_id IS NULL
                         AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id) 
                                                      FROM stock_picking, account_invoice 
                                                      WHERE stock_picking.type_declaration='fin_mois' 
                                                      AND stock_picking.invoice_id= account_invoice.id 
                                                      AND account_invoice.date_invoice>= %s 
                                                      AND account_invoice.date_invoice<= %s 
                                                      AND account_invoice.type IN ('out_invoice', 'out_refund') 
                                                      AND (account_invoice.state='open' OR account_invoice.state='paid'))
                         AND account_invoice_line.id IN (SELECT DISTINCT(stock_move.invoice_line_id)
                                                                FROM stock_move, account_invoice_line, stock_picking
                                                                WHERE stock_picking.type_declaration='fin_mois'
                                                                AND stock_picking.invoice_id= account_invoice.id
                                                                AND account_invoice.date_invoice>= %s 
                                                                AND account_invoice.date_invoice<= %s
                                                                AND account_invoice.type IN ('out_invoice','out_refund')
                                                                AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                                AND stock_move.picking_id=stock_picking.id
                                                                AND stock_move.invoice_line_id=account_invoice_line.id)"""
        
        self.cr.execute(sqlstr, (var, self._get_start_date(data),self._get_end_date(data), self._get_start_date(data),self._get_end_date(data),))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
    def total_tnd(self, data, var):        
        sqlstr="""SELECT SUM(CASE when account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total) ELSE (-1*account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total)) END)
                    FROM account_invoice,account_invoice_line, res_partner 
                   	WHERE account_invoice.partner_id = res_partner.id
                         AND res_partner.name = %s
                         AND account_invoice.id = account_invoice_line.invoice_id
                         AND account_invoice.transit_titre_id IS NULL
                         AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id) 
                                                    FROM stock_picking, account_invoice 
                                                    WHERE stock_picking.type_declaration='fin_mois' 
                                                    AND stock_picking.invoice_id= account_invoice.id 
                                                    AND account_invoice.date_invoice>= %s 
                                                    AND account_invoice.date_invoice<= %s 
                                                    AND account_invoice.type IN ('out_invoice', 'out_refund') 
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid'))
                        AND account_invoice_line.id IN (SELECT DISTINCT(stock_move.invoice_line_id)
                                                               FROM stock_move, account_invoice_line, stock_picking
                                                               WHERE stock_picking.type_declaration='fin_mois'
                                                               AND stock_picking.invoice_id= account_invoice.id
                                                               AND account_invoice.date_invoice>= %s 
                                                               AND account_invoice.date_invoice<= %s
                                                               AND account_invoice.type IN ('out_invoice','out_refund')
                                                               AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                               AND stock_move.picking_id=stock_picking.id
                                                               AND stock_move.invoice_line_id=account_invoice_line.id)"""
        self.cr.execute(sqlstr, (var, self._get_start_date(data),self._get_end_date(data),self._get_start_date(data),self._get_end_date(data), ))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
    def total_remise(self, data, resident, var):        
        if resident == 'R' :
            sqlstr="""SELECT SUM(CASE when account_invoice.type = 'out_invoice' THEN ((account_invoice_line.quantity * account_invoice_line.discount * (account_invoice_line.price_unit*(account_invoice.cc_amount_total/account_invoice.amount_total)))/100) ELSE (-1*((account_invoice_line.quantity * account_invoice_line.discount * (account_invoice_line.price_unit*(account_invoice.cc_amount_total/account_invoice.amount_total)))/100)) END) 
                        FROM account_invoice_line,account_invoice,  res_partner 
                       	WHERE account_invoice.id = account_invoice_line.invoice_id   
                        AND account_invoice_line.partner_id = res_partner.id 
                        AND res_partner.name = %s 
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id) 
                                                        FROM stock_picking, account_invoice 
                                                        WHERE stock_picking.type_declaration='fin_mois' 
                                                        AND stock_picking.invoice_id= account_invoice.id 
                                                        AND account_invoice.date_invoice>= %s 
                                                        AND account_invoice.date_invoice<= %s 
                                                        AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid'))
                       AND account_invoice_line.id IN (SELECT DISTINCT(stock_move.invoice_line_id)
                                                              FROM stock_move, account_invoice_line, stock_picking
                                                              WHERE stock_picking.type_declaration='fin_mois'
                                                              AND stock_picking.invoice_id= account_invoice.id
                                                              AND account_invoice.date_invoice>= %s 
                                                              AND account_invoice.date_invoice<= %s
                                                              AND account_invoice.type IN ('out_invoice','out_refund')
                                                              AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                              AND stock_move.picking_id=stock_picking.id
                                                              AND stock_move.invoice_line_id=account_invoice_line.id)"""
            self.cr.execute(sqlstr, (var, self._get_start_date(data),self._get_end_date(data),self._get_start_date(data),self._get_end_date(data), ))
        else :
            sqlstr="""SELECT SUM(CASE when account_invoice.type = 'out_invoice' THEN ((account_invoice_line.quantity * account_invoice_line.discount * account_invoice_line.price_unit)/100) ELSE (-1*((account_invoice_line.quantity * account_invoice_line.discount * account_invoice_line.price_unit)/100)) END) 
                        FROM account_invoice_line, account_invoice, res_partner 
                       	WHERE account_invoice.id = account_invoice_line.invoice_id
                        AND account_invoice_line.partner_id = res_partner.id 
                        AND account_invoice.transit_titre_id IS NULL
                        AND res_partner.name = %s 
                        AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id) 
                                                        FROM stock_picking, account_invoice 
                                                        WHERE stock_picking.type_declaration='fin_mois' 
                                                        AND stock_picking.invoice_id= account_invoice.id 
                                                        AND account_invoice.date_invoice>= %s 
                                                        AND account_invoice.date_invoice<= %s 
                                                        AND account_invoice.type IN ('out_invoice', 'out_refund')  
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid'))
                       AND account_invoice_line.id IN (SELECT DISTINCT(stock_move.invoice_line_id)
                                                              FROM stock_move, account_invoice_line, stock_picking
                                                              WHERE stock_picking.type_declaration='fin_mois'
                                                              AND stock_picking.invoice_id= account_invoice.id
                                                              AND account_invoice.date_invoice>= %s 
                                                              AND account_invoice.date_invoice<= %s
                                                              AND account_invoice.type IN ('out_invoice','out_refund')
                                                              AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                              AND stock_move.picking_id=stock_picking.id
                                                              AND stock_move.invoice_line_id=account_invoice_line.id)"""
            self.cr.execute(sqlstr, (var, self._get_start_date(data),self._get_end_date(data),self._get_start_date(data),self._get_end_date(data), ))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
     

    def nb_colis(self,data,var):       
        picking_obj = self.pool.get('stock.picking')
        sqlstr="""SELECT distinct stock_picking.id as picking_id
                  	FROM account_invoice, account_invoice_line,  res_partner , stock_picking
                 	WHERE account_invoice.partner_id = res_partner.id
                    AND res_partner.name = %s 
                    AND stock_picking.invoice_id = account_invoice.id
                    AND account_invoice.id = account_invoice_line.invoice_id
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice_line.id IN (SELECT DISTINCT(stock_move.invoice_line_id)
                                                         FROM stock_move, account_invoice_line, stock_picking
                                                         WHERE stock_picking.type_declaration='fin_mois'
                                                         AND stock_picking.invoice_id= account_invoice.id
                                                         AND account_invoice.date_invoice>= %s 
                                                         AND account_invoice.date_invoice<= %s
                                                         AND account_invoice.type IN ('out_invoice','out_refund')
                                                         AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                         AND stock_move.picking_id=stock_picking.id
                                                         AND stock_move.invoice_line_id=account_invoice_line.id)
              """
        self.cr.execute(sqlstr,(var,self._get_start_date(data),self._get_end_date(data)))
        total=0 
        for r in self.cr.fetchall():
            picking_id=picking_obj.browse(self.cr, self.uid,r[0],context=data['form']['used_context'])
            if picking_id.picking_type_code=='outgoing' :
                if picking_id.nb_colis:
                    nb_colis= picking_id.nb_colis
                else:    
                    nb_colis= picking_id.nb_colis_calculated
            else:     
                if picking_id.nb_colis:
                    nb_colis= (-1*picking_id.nb_colis)
                else:    
                    nb_colis= (-1*picking_id.nb_colis_calculated)            
            total=total+nb_colis
        return total

    def poids(self,data,var):
        picking_obj = self.pool.get('stock.picking')
        sqlstr="""SELECT DISTINCT stock_picking.id as picking_id
                  	FROM account_invoice, account_invoice_line, res_partner , stock_picking
                 	WHERE account_invoice.partner_id = res_partner.id
                    AND res_partner.name = %s 
                    AND stock_picking.invoice_id = account_invoice.id
                    AND account_invoice.id = account_invoice_line.invoice_id
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice_line.id IN (SELECT DISTINCT(stock_move.invoice_line_id)
                                                       FROM stock_move, account_invoice_line, stock_picking
                                                       WHERE stock_picking.type_declaration='fin_mois'
                                                       AND stock_picking.invoice_id= account_invoice.id
                                                       AND account_invoice.date_invoice>= %s 
                                                       AND account_invoice.date_invoice<= %s
                                                       AND account_invoice.type IN ('out_invoice','out_refund')
                                                       AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                       AND stock_move.picking_id=stock_picking.id
                                                       AND stock_move.invoice_line_id=account_invoice_line.id)
            """
        self.cr.execute(sqlstr,(var,self._get_start_date(data),self._get_end_date(data)))
        total=0
        for r in self.cr.fetchall():
            picking_id=picking_obj.browse(self.cr, self.uid,r[0],context=data['form']['used_context'])
            if picking_id.picking_type_code=='outgoing' :
                poids=picking_id.poids_brut_calculated
            else:     
                poids= (-1*picking_id.poids_brut_calculated)
            total=total+poids
        return total       
        
class report_facture_globale_partner(osv.AbstractModel):
    _name = 'report.transit_cmc.report_factureglobalepartner'
    _inherit = 'report.abstract_report'
    _template = 'transit_cmc.report_factureglobalepartner'
    _wrapped_report_class = facture_globale_partner
  