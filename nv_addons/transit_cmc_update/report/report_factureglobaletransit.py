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
#from openerp.tools.amount_to_text import amount_to_text_fr
from openerp.addons.amount_to_text_fr import amount_to_text_fr
from openerp.addons.transit_cmc.report import report_factureglobaletransit
import logging
_logger = logging.getLogger(__name__)

class facture_globale_transit(report_factureglobaletransit.facture_globale_transit):
           
    def __init__(self, cr, uid, name, context):
        super(facture_globale_transit, self).__init__(cr, uid, name, context=context)
        self.context = context
        self.localcontext.update( {
            'states': self._states,
            'get_ngp': self._get_ngp,
            'get_ngp_name': self._get_ngp_name,
            'get_ngp_lines':self._get_ngp_lines,
            'get_ngp_total':self._get_ngp_total,
            'get_total_eur':self._get_total_eur,
            'get_total_tnd':self._get_total_tnd,
            'get_amount_to_text_tnd':self._get_amount_to_text_tnd,
            'get_nb_colis':self._get_nb_colis,
            'get_total_remise': self._get_total_remise,
            
        })

    
    def _states(self, data):
        if self._get_state(data) !='':
            sqlstr="""
                    SELECT res_country_state.name,res_country_state.id
                    FROM account_invoice, res_partner
                    LEFT JOIN res_country_state ON (res_country_state.id=res_partner.state_id)      
                    WHERE account_invoice.partner_id = res_partner.id
                    AND res_country_state.id= %s
                    AND res_partner.resident='R'
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice.id in (SELECT DISTINCT(stock_picking.invoice_id)
                                                FROM stock_picking, account_invoice
                                                WHERE stock_picking.type_declaration='fin_mois'
                                                AND stock_picking.invoice_id= account_invoice.id
                                                AND account_invoice.date_invoice >= %s 
                                                AND account_invoice.date_invoice <= %s
                                                AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                AND (account_invoice.state='open' OR account_invoice.state='paid'))
                    GROUP BY res_country_state.name,res_country_state.id
                    ORDER BY res_country_state.name             
            """
            self.cr.execute(sqlstr, (self._get_state_id(data), self._get_start_date(data), self._get_end_date(data), ))
        else:
            sqlstr="""
                    SELECT res_country_state.name,res_country_state.id
                    FROM account_invoice, res_partner
                    LEFT JOIN res_country_state ON (res_country_state.id=res_partner.state_id)      
                    WHERE account_invoice.partner_id = res_partner.id
                    AND res_partner.resident='R'
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice.id in (SELECT DISTINCT(stock_picking.invoice_id)
                                                FROM stock_picking, account_invoice
                                                WHERE stock_picking.type_declaration='fin_mois'
                                                AND stock_picking.invoice_id= account_invoice.id
                                                AND account_invoice.date_invoice >= %s 
                                                AND account_invoice.date_invoice <= %s
                                                AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                AND (account_invoice.state='open' OR account_invoice.state='paid'))
                    GROUP BY res_country_state.name,res_country_state.id
                    ORDER BY res_country_state.name 
                    """
            self.cr.execute(sqlstr, (self._get_start_date(data), self._get_end_date(data), ))
        res = self.cr.fetchall()
        return res
      
    def _get_ngp(self, data, state_id): 
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        sqlstr="""SELECT
                        DISTINCT product_template.code_ngp
                    FROM account_invoice,
                        account_invoice_line,
                        product_product,
                        product_template
                    WHERE account_invoice.partner_id IN (SELECT id FROM res_partner WHERE state_id=%s AND resident='R')
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice_line.product_id = product_product.id 
                    AND product_product.product_tmpl_id = product_template.id
                    AND account_invoice.id = account_invoice_line.invoice_id
                    AND account_invoice.id IN (
                                                SELECT DISTINCT(stock_picking.invoice_id)
                                                FROM stock_picking, account_invoice
                                                WHERE stock_picking.type_declaration='fin_mois'
                                                AND stock_picking.invoice_id= account_invoice.id
                                                AND account_invoice.date_invoice>= %s  
                                                AND account_invoice.date_invoice<= %s  
                                                AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                )
                    AND account_invoice_line.id IN (
                                                    SELECT DISTINCT(stock_move.invoice_line_id)
                                                    FROM stock_move, account_invoice_line, stock_picking
                                                    WHERE stock_picking.type_declaration='fin_mois'
                                                    AND stock_picking.invoice_id= account_invoice.id
                                                    AND account_invoice.date_invoice>= %s 
                                                    AND account_invoice.date_invoice<= %s  
                                                    AND account_invoice.type IN ('out_invoice','out_refund')
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                    AND stock_move.picking_id=stock_picking.id
                                                    AND stock_move.invoice_line_id=account_invoice_line.id
                                                    )                             
                    ORDER BY product_template.code_ngp
         
                  
                """
        self.cr.execute(sqlstr, (state_id, start_date,end_date, start_date,end_date,))
        res = self.cr.fetchall()
        return res

    def _get_ngp_name(self, ngp):
        sqlstr="""SELECT DISTINCT code_ngp.name
                    FROM code_ngp
                    LEFT JOIN product_category ON (code_ngp.categ_id=product_category.id)
                    WHERE product_category.code_ngp = '""" + str(ngp[0]) + """'"""                  
        
        #_logger.info('SQL :%s', sqlstr)
        self.cr.execute(sqlstr)
        res = self.cr.fetchone() or ''
        if res !='':
            return res[0] 
        else:
            return res
    
    def _get_ngp_lines(self, data, state_id, ngp): 
        #_logger.info("*** NGP LINES ***")
        #_logger.info("*** NGP LINES ***: %s", state_id)
        #_logger.info("*** NGP LINES ***: %s", ngp)
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        sqlstr="""
                SELECT s.qty, s.name AS categ, s.eur/s.qty AS pu_eur, s.eur, s.tnd/s.qty AS pu_tnd, s.tnd, s.poids AS poids, 
                CASE WHEN s.uom_name = 'Unit' 
                        THEN 'Unité'                                               
                    WHEN s.uom_name = 'Weight'
                        THEN 'Kg'
                    ELSE s.uom_name                     
                END AS unite
                FROM (
                        SELECT  SUM(CASE WHEN account_invoice.type = 'out_invoice' 
                                            THEN 
                                                ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)                                               
                                            ELSE
                                               ROUND(-1*account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                                              
                                            END) AS qty,
                                product_category.name,
                                SUM(CASE when account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal ELSE (-1*account_invoice_line.price_subtotal) END) AS eur,
                                SUM(CASE when account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total) ELSE (-1*account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total)) END) AS tnd,
                                product_uom_categ.name AS uom_name,
                                SUM(CASE WHEN product_uom_categ.name IN ('Weight' , 'KG') 
                                        THEN CASE WHEN account_invoice.type = 'out_invoice' 
                                                THEN 
                                                    ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                                                ELSE
                                                    ROUND(-1*account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                                            END 
                                        ELSE CASE WHEN account_invoice.type = 'out_invoice' 
                                                THEN 
                                                    ROUND(stock_move.product_weight,3)
                                                ELSE
                                                    ROUND(-1*stock_move.product_weight,3)
                                            END 
                                    END) AS  poids
                        FROM    account_invoice,
                                account_invoice_line
                                LEFT JOIN product_uom  ON product_uom.id=account_invoice_line.uos_id
                                LEFT JOIN product_uom_categ ON product_uom.category_id = product_uom_categ.id,
                                product_product,
                                product_template,
                                product_category,
                                stock_move                       
                        WHERE account_invoice.partner_id IN (SELECT id FROM res_partner WHERE state_id=%s AND resident='R')
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice_line.product_id = product_product.id 
                        AND product_product.product_tmpl_id = product_template.id
                        AND product_template.categ_id = product_category.id
                        AND product_template.code_ngp = %s
                        AND account_invoice.id = account_invoice_line.invoice_id
                        AND stock_move.invoice_line_id=account_invoice_line.id
                        AND account_invoice.id IN 
                                                (
                                                    SELECT DISTINCT(stock_picking.invoice_id)
                                                    FROM stock_picking, account_invoice
                                                    WHERE stock_picking.type_declaration='fin_mois'
                                                    AND stock_picking.invoice_id= account_invoice.id
                                                    AND account_invoice.date_invoice>= %s 
                                                    AND account_invoice.date_invoice<= %s
                                                    AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                )
                        AND account_invoice_line.id IN 
                                                    (
                                                        SELECT DISTINCT(stock_move.invoice_line_id)
                                                        FROM stock_move, account_invoice_line, stock_picking
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s 
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice','out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                        AND stock_move.picking_id=stock_picking.id
                                                        AND stock_move.invoice_line_id=account_invoice_line.id
                                                    ) 
                        GROUP BY   product_category.name,
                                   product_template.code_ngp,
                                   product_category.poids,
                                   product_uom_categ.name
                        ORDER BY product_template.code_ngp
                    )s
                WHERE s.qty > 0
                  
    """
        #_logger.info('SQL: %s', sqlstr)
        self.cr.execute(sqlstr, (state_id, ngp, start_date,end_date, start_date,end_date,))
        res = self.cr.fetchall()
        return res

    def _get_ngp_total(self, data, state_id, ngp): 
        #_logger.info("*** NGP TOTAL ***")
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        sqlstr="""
                SELECT SUM(s.qty) AS qty, s.name AS ngp, AVG(ROUND(s.eur/s.qty,2)) AS pu_eur, SUM(s.eur) AS eur, AVG(ROUND(s.tnd/s.qty,3)) AS pu_tnd, SUM(s.tnd) AS tnd,
                       SUM(s.poids) AS poids
                FROM (
                        SELECT  SUM(CASE WHEN account_invoice.type = 'out_invoice' 
                                            THEN 
                                                ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)                                               
                                            ELSE
                                               ROUND(-1*account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                                              
                                            END) AS qty,
                                code_ngp.name,
                                product_template.code_ngp,
                                SUM(CASE WHEN account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal ELSE (-1*account_invoice_line.price_subtotal) END) AS eur,
                                SUM(CASE WHEN account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total) ELSE (-1*account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total)) END ) AS tnd,
                                product_uom_categ.name AS uom_name,
                                SUM(CASE WHEN product_uom_categ.name IN ('Weight' , 'KG')
                    THEN CASE WHEN account_invoice.type = 'out_invoice' 
                            THEN 
                                ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                            ELSE
                                ROUND(-1*account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                        END 
                    ELSE CASE WHEN account_invoice.type = 'out_invoice' 
                            THEN 
                                ROUND(stock_move.product_weight,3)
                            ELSE
                                ROUND(-1*stock_move.product_weight,3)
                        END END) AS  poids
                        FROM    account_invoice,
                                account_invoice_line
                                LEFT JOIN product_uom  ON product_uom.id=account_invoice_line.uos_id
                                LEFT JOIN product_uom_categ ON product_uom.category_id = product_uom_categ.id,
                                product_product,
                                product_template,
                                product_category  
                                LEFT JOIN code_ngp ON (code_ngp.categ_id=product_category.id),
                                stock_move                       
                        WHERE account_invoice.partner_id IN (SELECT id FROM res_partner WHERE state_id=%s AND resident='R')
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice_line.product_id = product_product.id 
                        AND product_product.product_tmpl_id = product_template.id
                        AND product_template.categ_id = product_category.id
                        AND product_template.code_ngp = %s
                        AND account_invoice.id = account_invoice_line.invoice_id
                        AND stock_move.invoice_line_id=account_invoice_line.id
                        AND account_invoice.id IN 
                                                (
                                                    SELECT DISTINCT(stock_picking.invoice_id)
                                                    FROM stock_picking, account_invoice
                                                    WHERE stock_picking.type_declaration='fin_mois'
                                                    AND stock_picking.invoice_id= account_invoice.id
                                                    AND account_invoice.date_invoice>= %s 
                                                    AND account_invoice.date_invoice<= %s
                                                    AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                )
                        AND account_invoice_line.id IN 
                                                    (
                                                        SELECT DISTINCT(stock_move.invoice_line_id)
                                                        FROM stock_move, account_invoice_line, stock_picking
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s 
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice','out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                        AND stock_move.picking_id=stock_picking.id
                                                        AND stock_move.invoice_line_id=account_invoice_line.id
                                                    ) 
                        GROUP BY   code_ngp.name,
                                   product_template.code_ngp,
                                   product_category.poids,
                                   product_uom_categ.name
                    )s
                WHERE s.qty > 0
                GROUP BY s.name
                  
    """
        self.cr.execute(sqlstr, (state_id, ngp, start_date,end_date, start_date,end_date,))
        res = self.cr.fetchall()
        return res 
    
    def _get_total_eur(self, data, state_id): 
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        sqlstr="""
                SELECT SUM(s.eur) AS eur
                FROM (
                        SELECT  SUM(CASE WHEN account_invoice.type = 'out_invoice' 
                                            THEN 
                                                ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)                                               
                                            ELSE
                                               ROUND(-1*account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                                              
                                            END) AS qty,
                                SUM(CASE WHEN account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal ELSE (-1*account_invoice_line.price_subtotal) END) AS eur,
                                SUM(CASE WHEN account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total) ELSE (-1*account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total)) END ) AS tnd
                        FROM    account_invoice,
                                account_invoice_line
                                LEFT JOIN product_uom  ON product_uom.id=account_invoice_line.uos_id                                 
                        WHERE account_invoice.partner_id IN (SELECT id FROM res_partner WHERE state_id=%s AND resident='R')
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice.id = account_invoice_line.invoice_id
                        AND account_invoice.id IN 
                                                (
                                                    SELECT DISTINCT(stock_picking.invoice_id)
                                                    FROM stock_picking, account_invoice
                                                    WHERE stock_picking.type_declaration='fin_mois'
                                                    AND stock_picking.invoice_id= account_invoice.id
                                                    AND account_invoice.date_invoice>= %s
                                                    AND account_invoice.date_invoice<= %s
                                                    AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                )
                        AND account_invoice_line.id IN 
                                                    (
                                                        SELECT DISTINCT(stock_move.invoice_line_id)
                                                        FROM stock_move, account_invoice_line, stock_picking
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice','out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                        AND stock_move.picking_id=stock_picking.id
                                                        AND stock_move.invoice_line_id=account_invoice_line.id
                                                    ) 
                        
                    )s
                WHERE s.qty > 0
                """
        
        self.cr.execute(sqlstr, (state_id, start_date,end_date, start_date,end_date,))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
    def _get_total_tnd(self, data, state_id):  
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)      
        sqlstr="""
                SELECT SUM(s.tnd) AS tnd
                FROM (
                        SELECT  SUM(CASE WHEN account_invoice.type = 'out_invoice' 
                                            THEN 
                                                ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)                                               
                                            ELSE
                                               ROUND(-1*account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                                              
                                            END) AS qty,
                                SUM(CASE WHEN account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal ELSE (-1*account_invoice_line.price_subtotal) END) AS eur,
                                SUM(CASE WHEN account_invoice.type = 'out_invoice' THEN account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total) ELSE (-1*account_invoice_line.price_subtotal*(account_invoice.cc_amount_total/account_invoice.amount_total)) END ) AS tnd
                        FROM    account_invoice,
                                account_invoice_line
                                LEFT JOIN product_uom  ON product_uom.id=account_invoice_line.uos_id                                 
                        WHERE account_invoice.partner_id IN (SELECT id FROM res_partner WHERE state_id=%s AND resident='R')
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice.id = account_invoice_line.invoice_id
                        AND account_invoice.id IN 
                                                (
                                                    SELECT DISTINCT(stock_picking.invoice_id)
                                                    FROM stock_picking, account_invoice
                                                    WHERE stock_picking.type_declaration='fin_mois'
                                                    AND stock_picking.invoice_id= account_invoice.id
                                                    AND account_invoice.date_invoice>= %s
                                                    AND account_invoice.date_invoice<= %s
                                                    AND account_invoice.type IN ('out_invoice', 'out_refund')
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                )
                        AND account_invoice_line.id IN 
                                                    (
                                                        SELECT DISTINCT(stock_move.invoice_line_id)
                                                        FROM stock_move, account_invoice_line, stock_picking
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice','out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                        AND stock_move.picking_id=stock_picking.id
                                                        AND stock_move.invoice_line_id=account_invoice_line.id
                                                    ) 
                        
                    )s
                WHERE s.qty > 0
                """
        self.cr.execute(sqlstr, (state_id, start_date,end_date,start_date,end_date, ))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
    def _get_amount_to_text_tnd(self, amount):
        text=amount_to_text_fr.amount_to_text_fr(amount,'DINARS')
        return text
    
    def _get_nb_colis(self, data, state_id):
        invoice_obj = self.pool.get('account.invoice')
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        if state_id:
            sqlstr="""SELECT account_invoice.id AS invoice_id
                        FROM account_invoice,res_partner 
                        WHERE account_invoice.partner_id = res_partner.id
                        AND res_partner.resident = 'R' 
                        AND res_partner.state_id = %s
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice.id IN (SELECT DISTINCT(stock_picking.invoice_id) 
                                                    FROM stock_picking, account_invoice 
                                                    WHERE stock_picking.type_declaration='fin_mois' 
                                                    AND stock_picking.invoice_id= account_invoice.id 
                                                    AND account_invoice.date_invoice >= %s
                                                    AND account_invoice.date_invoice <= %s
                                                    AND account_invoice.type IN ('out_invoice','out_refund')
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid'))
                """
            self.cr.execute(sqlstr,(state_id,start_date,end_date,))
           
        total=0
        for r in self.cr.fetchall():
            invoice_id=invoice_obj.browse(self.cr, self.uid,r[0],context=data['form']['used_context'])
            if invoice_id.type=='out_invoice':
                if invoice_id.nb_colis:
                    nb_colis=  invoice_id.nb_colis
                else:
                    nb_colis=invoice_id.nb_colis_calculated
            else:
                if invoice_id.nb_colis:
                    nb_colis= -1*invoice_id.nb_colis
                else:
                    nb_colis= -1*invoice_id.nb_colis_calculated
            total=total+nb_colis
        return total
        
    def _get_total_remise(self, data, state_id):
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        if state_id:
            sqlstr="""SELECT SUM(CASE WHEN s.type='out_invoice' THEN s.discount ELSE -1*s.discount END)
                        FROM(
                            SELECT (account_invoice_line.quantity * account_invoice_line.discount * (account_invoice_line.price_unit*(account_invoice.sale_rate)))/100 AS discount, account_invoice.type 
                            FROM account_invoice_line,account_invoice,res_partner 
                            WHERE  account_invoice.id = account_invoice_line.invoice_id   
                            AND account_invoice_line.partner_id = res_partner.id 
                            AND res_partner.resident = 'R'
                            AND res_partner.state_id = %s 
                            AND account_invoice.id IN (SELECT distinct(stock_picking.invoice_id) 
                                            FROM stock_picking, account_invoice 
                                            WHERE stock_picking.type_declaration='fin_mois' 
                                            AND stock_picking.invoice_id= account_invoice.id 
                                            AND account_invoice.date_invoice>= %s 
                                            AND account_invoice.date_invoice<= %s 
                                            AND account_invoice.type IN ('out_invoice','out_refund')
                                            AND (account_invoice.state='open' OR account_invoice.state='paid')))s
            """
        self.cr.execute(sqlstr,(state_id,start_date,end_date,))                    
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
class report_facture_globale_transit(osv.AbstractModel):
    _name = 'report.transit_cmc.report_factureglobaletransit'
    _inherit = 'report.abstract_report'
    _template = 'transit_cmc.report_factureglobaletransit'
    _wrapped_report_class = facture_globale_transit
  
