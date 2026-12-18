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
from openerp.addons.transit_cmc.report import report_factureglobalepartner
import logging
_logger = logging.getLogger(__name__)

class facture_globale_partner(report_factureglobalepartner.facture_globale_partner):
           
    def __init__(self, cr, uid, name, context):
        super(facture_globale_partner, self).__init__(cr, uid, name, context=context)
        self.context = context
        self.localcontext.update( {
            'get_view_cl_only':self._get_view_cl_only,
            'get_view_invoices':self._get_view_invoices,
            'get_invoices':self._get_invoices,           
            'get_ngp': self._get_ngp,
            'get_ngp_name': self._get_ngp_name,
            'get_ngp_lines':self._get_ngp_lines,
            'get_ngp_total':self._get_ngp_total,
            'get_total_eur':self._get_total_eur,
            'get_total_tnd':self._get_total_tnd,
            'get_poids':self._get_poids,
            'get_amount_to_text_tnd':self._get_amount_to_text_tnd,
            'get_amount_to_text_eur':self._get_amount_to_text_eur,
            'get_nb_colis':self._get_nb_colis,
            'get_total_remise': self._get_total_remise,
            
        })

    
    def _get_invoices(self, data, var):
        
        invoice_obj = self.pool.get('account.invoice')
        invoices=[]
        sqlstr="""SELECT account_invoice.id
                    FROM account_invoice
                    WHERE account_invoice.partner_id =%s
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice.id IN (SELECT distinct(stock_picking.invoice_id)
                                     FROM stock_picking, account_invoice
                                     WHERE stock_picking.type_declaration='fin_mois'
                                     AND stock_picking.invoice_id= account_invoice.id
                                     AND account_invoice.date_invoice>= %s 
                                     AND account_invoice.date_invoice<= %s
                                     AND account_invoice.type IN ('out_invoice')
                                     AND (account_invoice.state='open' OR account_invoice.state='paid'))"""
        self.cr.execute(sqlstr, (var, self._get_start_date(data),self._get_end_date(data), ))
        for res in self.cr.fetchall():
            invoice_id=invoice_obj.browse(self.cr, self.uid,res[0],context=data['form']['used_context']) 
            ret_invoices=[]
            for picking in invoice_id.picking_ids:
                if picking.return_ids:
                    for ret in picking.return_ids:
                        ret_invoices.append(ret.invoice_id.id)
            ret_invoice=invoice_obj.browse(self.cr, self.uid,ret_invoices,context=data['form']['used_context']) 
            total_refund=0
            if ret_invoice:               
                for inv in ret_invoice:                    
                    if inv.date_invoice >= self._get_start_date(data) and inv.date_invoice<= self._get_end_date(data) and inv.type_declaration=='Fin du mois' and not inv.transit_titre_id:
                        total_refund=total_refund+inv.amount_total
            if invoice_id.amount_total-total_refund>0 and invoice_id.number not in invoices:
                invoices.append(invoice_id.number)
        return ','.join(invoices)
    
    def _get_view_cl_only(self, data):
        if data.get('form', False) and data['form'].get('view_cl_only', False):
            return data['form']['view_cl_only']
        return 'False'
    
    def _get_view_invoices(self, data):
        if data.get('form', False) and data['form'].get('view_invoices', False):
            return data['form']['view_invoices']
        return 'False'
    
    def _get_ngp(self, data, partner): 
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        sqlstr=""" SELECT
                        DISTINCT product_template.code_ngp
                    FROM account_invoice,
                        account_invoice_line,
                        product_product,
                        product_template
                    WHERE account_invoice.partner_id = %s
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
                                                    FROM stock_move, account_invoice_line, stock_picking, account_invoice
                                                    WHERE stock_picking.type_declaration='fin_mois'
                                                    AND stock_picking.invoice_id= account_invoice.id
                                                    AND account_invoice.date_invoice>= %s 
                                                    AND account_invoice.date_invoice<= %s  
                                                    AND account_invoice.type IN ('out_invoice','out_refund')
                                                    AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                    AND stock_move.picking_id=stock_picking.id
                                                    AND stock_move.invoice_line_id=account_invoice_line.id
                                                    AND stock_move.state='done'
                                                    )                             
                    ORDER BY product_template.code_ngp
         
                  
                """
        self.cr.execute(sqlstr, (partner, start_date,end_date,start_date,end_date,))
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
    
    def _get_ngp_lines(self, data, partner, ngp): 
        #_logger.info("*** NGP LINES ***")
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        sqlstr="""
                SELECT s.qty, s.name AS categ, s.eur/s.qty AS pu_eur, s.eur, s.tnd/s.qty AS pu_tnd, s.tnd, s.poids  AS poids, 
                CASE WHEN s.uom_name = 'Unit' 
                        THEN 'Unité'                                               
                    WHEN s.uom_name = 'Weight'
                        THEN 'Kg'
                    ELSE s.uom_name                     
                END AS unite
                FROM (
                        SELECT  SUM(CASE WHEN account_invoice.type = 'out_invoice' 
                                            THEN 
                                                CASE WHEN report_product_bom.qty > 0 THEN ROUND(report_product_bom.qty*ROUND(1/product_uom.factor,5),3)
                                                    ELSE ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3) 
                                                END                                               
                                            ELSE
                                                CASE WHEN report_product_bom.qty > 0 THEN -1*ROUND(report_product_bom.qty*ROUND(1/product_uom.factor,5),3)
                                                    ELSE  -1*ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3) 
                                                END
                                              
                                              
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
                                                    -1*ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                                            END 
                                        ELSE CASE WHEN account_invoice.type = 'out_invoice' 
                                                THEN 
                                                    ROUND(stock_move.product_weight,3)
                                                ELSE
                                                    -1*ROUND(stock_move.product_weight,3)
                                            END 
                                    END) AS  poids
                        FROM    account_invoice,
                                account_invoice_line
                                LEFT JOIN product_uom  ON product_uom.id=account_invoice_line.uos_id
                                LEFT JOIN product_uom_categ ON product_uom.category_id = product_uom_categ.id,
                                product_product
                                LEFT JOIN report_product_bom  ON product_product.id=report_product_bom.product_id,
                                product_template,
                                product_category,
                                stock_move                       
                        WHERE account_invoice.partner_id = %s
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice_line.product_id = product_product.id 
                        AND product_product.product_tmpl_id = product_template.id
                        AND product_template.categ_id = product_category.id
                        AND product_template.code_ngp = %s
                        AND account_invoice.id = account_invoice_line.invoice_id
                        AND stock_move.invoice_line_id=account_invoice_line.id
                        AND stock_move.state='done'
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
                                                        FROM stock_move, account_invoice_line, stock_picking, account_invoice
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s 
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice','out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                        AND stock_move.picking_id=stock_picking.id
                                                        AND stock_move.invoice_line_id=account_invoice_line.id
                                                        AND stock_move.state='done'
                                                    ) 
                        GROUP BY   product_category.name,
                                   product_template.code_ngp,
                                   product_category.poids,
                                   product_uom_categ.name
                        ORDER BY product_template.code_ngp
                    )s
                WHERE s.qty > 0
                  
    """
        #_logger.info('SQL: %', sqlstr)
        self.cr.execute(sqlstr, (partner, ngp, start_date,end_date, start_date,end_date,))
        res = self.cr.fetchall()
        return res
    
    def _get_ngp_total(self, data, partner, ngp): 
        #_logger.info("*** NGP TOTAL ***")
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        sqlstr="""
                SELECT SUM(s.qty) AS qty, s.name AS ngp, AVG(ROUND(s.eur/s.qty,2)) AS pu_eur, SUM(s.eur) AS eur, AVG(ROUND(s.tnd/s.qty,3)) AS pu_tnd, SUM(s.tnd) AS tnd,
                       SUM(s.poids) AS poids
                FROM (
                        SELECT  SUM(CASE WHEN account_invoice.type = 'out_invoice' 
                                            THEN 
                                                CASE WHEN report_product_bom.qty > 0 THEN ROUND(report_product_bom.qty*ROUND(1/product_uom.factor,5),3)
                                                    ELSE ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3) 
                                                END                                               
                                            ELSE
                                                CASE WHEN report_product_bom.qty > 0 THEN -1*ROUND(report_product_bom.qty*ROUND(1/product_uom.factor,5),3)
                                                    ELSE  -1*ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3) 
                                                END
                                              
                                              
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
                                product_product
                                LEFT JOIN report_product_bom  ON product_product.id=report_product_bom.product_id,
                                product_template,
                                product_category  
                                LEFT JOIN code_ngp ON (code_ngp.categ_id=product_category.id),
                                stock_move                       
                        WHERE account_invoice.partner_id = %s
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice_line.product_id = product_product.id 
                        AND product_product.product_tmpl_id = product_template.id
                        AND product_template.categ_id = product_category.id
                        AND product_template.code_ngp = %s
                        AND account_invoice.id = account_invoice_line.invoice_id
                        AND stock_move.invoice_line_id=account_invoice_line.id
                        AND stock_move.state='done'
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
                                                        FROM stock_move, account_invoice_line, stock_picking, account_invoice
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s 
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice','out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                        AND stock_move.picking_id=stock_picking.id
                                                        AND stock_move.invoice_line_id=account_invoice_line.id
                                                        AND stock_move.state='done'
                                                    ) 
                        GROUP BY   code_ngp.name,
                                   product_template.code_ngp,
                                   product_category.poids,
                                   product_uom_categ.name
                    )s
                WHERE s.qty > 0
                GROUP BY s.name
                  
    """
        self.cr.execute(sqlstr, (partner, ngp, start_date,end_date, start_date,end_date,))
        res = self.cr.fetchall()
        return res 
        
    def _get_total_eur(self, data, var): 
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
                        WHERE account_invoice.partner_id = %s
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
                                                        AND stock_move.state='done'
                                                    ) 
                        
                    )s
                WHERE s.qty > 0
                """
        
        self.cr.execute(sqlstr, (var, start_date,end_date, start_date,end_date,))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
    def _get_total_tnd(self, data, var):  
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
                        WHERE account_invoice.partner_id = %s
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
                                                        FROM stock_move, account_invoice_line, stock_picking, account_invoice
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice','out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                        AND stock_move.picking_id=stock_picking.id
                                                        AND stock_move.invoice_line_id=account_invoice_line.id
                                                        AND stock_move.state='done'
                                                    ) 
                        
                    )s
                WHERE s.qty > 0
                """
        self.cr.execute(sqlstr, (var, start_date,end_date,start_date,end_date, ))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
     
    def _get_poids(self, data, var):
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        invoice_obj = self.pool.get('account.invoice')
        total_poids=0
        sqlstr="""SELECT account_invoice.id
                    FROM account_invoice
                    WHERE account_invoice.partner_id =%s
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice.id IN (SELECT distinct(stock_picking.invoice_id)
                                     FROM stock_picking, account_invoice
                                     WHERE stock_picking.type_declaration='fin_mois'
                                     AND stock_picking.invoice_id= account_invoice.id
                                     AND account_invoice.date_invoice>= %s 
                                     AND account_invoice.date_invoice<= %s
                                     AND account_invoice.type IN ('out_invoice')
                                     AND (account_invoice.state='open' OR account_invoice.state='paid'))"""
        self.cr.execute(sqlstr, (var, start_date,end_date, ))
        for res in self.cr.fetchall():
            invoice_id=invoice_obj.browse(self.cr, self.uid,res[0],context=data['form']['used_context']) 
            if invoice_id.poids_brut >  0:
                total_poids+=invoice_id.poids_brut
            else:
                total_poids+=invoice_id.poids_brut_calculated
            ret_invoices=[]
            for picking in invoice_id.picking_ids:
                if picking.return_ids:
                    for ret in picking.return_ids:
                        ret_invoices.append(ret.invoice_id.id)
            ret_invoice=invoice_obj.browse(self.cr, self.uid,ret_invoices,context=data['form']['used_context']) 
            if ret_invoice:               
                for inv in ret_invoice:
                    if inv.poids_brut >  0:
                        total_poids-=invoice_id.poids_brut
                    else:
                        total_poids-=invoice_id.poids_brut_calculated
        if total_poids >0:
            return total_poids
        else:
            return 0 
        '''start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)       
        sqlstr="""
                SELECT 
                    SUM(s.poids) AS poids
                FROM (
                        SELECT  SUM(CASE WHEN account_invoice.type = 'out_invoice' 
                                        THEN 
                                            ROUND(account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)                                               
                                        ELSE
                                            ROUND(-1*account_invoice_line.quantity*ROUND(1/product_uom.factor,5),3)
                                              
                                        END) AS qty,                                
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
                                stock_move                       
                        WHERE account_invoice.partner_id = %s
                        AND account_invoice.transit_titre_id IS NULL
                        AND account_invoice.id = account_invoice_line.invoice_id
                        AND stock_move.invoice_line_id=account_invoice_line.id
                        AND stock_move.state='done'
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
                                                        FROM stock_move, account_invoice_line, stock_picking, account_invoice
                                                        WHERE stock_picking.type_declaration='fin_mois'
                                                        AND stock_picking.invoice_id= account_invoice.id
                                                        AND account_invoice.date_invoice>= %s 
                                                        AND account_invoice.date_invoice<= %s
                                                        AND account_invoice.type IN ('out_invoice','out_refund')
                                                        AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                        AND stock_move.picking_id=stock_picking.id
                                                        AND stock_move.invoice_line_id=account_invoice_line.id
                                                        AND stock_move.state='done'
                                                    ) 
                        
                    )s
                WHERE s.qty > 0
                """
        
        self.cr.execute(sqlstr, (var, start_date,end_date,start_date,end_date, ))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res'''
    
    def _get_nb_colis(self, data, var):  
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        invoice_obj = self.pool.get('account.invoice')
        total_colis=0
        sqlstr="""SELECT account_invoice.id
                    FROM account_invoice
                    WHERE account_invoice.partner_id =%s
                    AND account_invoice.transit_titre_id IS NULL
                    AND account_invoice.id IN (SELECT distinct(stock_picking.invoice_id)
                                     FROM stock_picking, account_invoice
                                     WHERE stock_picking.type_declaration='fin_mois'
                                     AND stock_picking.invoice_id= account_invoice.id
                                     AND account_invoice.date_invoice>= %s 
                                     AND account_invoice.date_invoice<= %s
                                     AND account_invoice.type IN ('out_invoice')
                                     AND (account_invoice.state='open' OR account_invoice.state='paid'))"""
        self.cr.execute(sqlstr, (var, start_date,end_date, ))
        for res in self.cr.fetchall():
            invoice_id=invoice_obj.browse(self.cr, self.uid,res[0],context=data['form']['used_context']) 
            if invoice_id.nb_colis >  0:
                total_colis+=invoice_id.nb_colis
            else:
                total_colis+=invoice_id.nb_colis_calculated
            ret_invoices=[]
            for picking in invoice_id.picking_ids:
                if picking.return_ids:
                    for ret in picking.return_ids:
                        ret_invoices.append(ret.invoice_id.id)
            ret_invoice=invoice_obj.browse(self.cr, self.uid,ret_invoices,context=data['form']['used_context']) 
            if ret_invoice:               
                for inv in ret_invoice:
                    if inv.nb_colis >  0:
                        total_colis-=invoice_id.nb_colis
                    else:
                        total_colis-=invoice_id.nb_colis_calculated
        if total_colis >0:
            return total_colis
        else:
            return 0
        '''      
        sqlstr="""
                SELECT SUM(s.nb_colis)
                FROM
                    (SELECT DISTINCT stock_picking.id, 
                        CASE WHEN account_invoice.type = 'out_invoice' 
                            THEN 
                                 stock_picking.nb_colis
                            ELSE
                                 -1*stock_picking.nb_colis
                            END AS nb_colis
                    FROM stock_picking, 
                        account_invoice
                    WHERE stock_picking.invoice_id=account_invoice.id
                    AND stock_picking.invoice_id IN (SELECT DISTINCT account_invoice.id                              
                                                    FROM    account_invoice,
                                                        account_invoice_line,
                                                        stock_move                       
                                                    WHERE account_invoice.partner_id = %s
                                                    AND account_invoice.transit_titre_id IS NULL
                                                    AND account_invoice.id = account_invoice_line.invoice_id
                                                    AND stock_move.invoice_line_id=account_invoice_line.id
                                                    AND stock_move.state='done'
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
                                                                    FROM stock_move, account_invoice_line, stock_picking, account_invoice
                                                                    WHERE stock_picking.type_declaration='fin_mois'
                                                                    AND stock_picking.invoice_id= account_invoice.id
                                                                    AND account_invoice.date_invoice>= %s 
                                                                    AND account_invoice.date_invoice<= %s
                                                                    AND account_invoice.type IN ('out_invoice','out_refund')
                                                                    AND (account_invoice.state='open' OR account_invoice.state='paid')
                                                                    AND stock_move.picking_id=stock_picking.id
                                                                    AND stock_move.invoice_line_id=account_invoice_line.id
                                                                    AND stock_move.state='done'
                                                                    )
                                                    )
                    )s
                """'''
        
        self.cr.execute(sqlstr, (var, start_date,end_date,start_date,end_date, ))
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
    
    def _get_amount_to_text_tnd(self, amount):
        text=amount_to_text_fr.amount_to_text_fr(amount,'DINARS')
        return text
    def _get_amount_to_text_eur(self, amount):
        text=amount_to_text_fr.amount_to_text_fr(amount,'EURO')
        return text
            
    def _get_total_remise(self, data, var):
        start_date=self._get_start_date(data)
        end_date=self._get_end_date(data)
        if var:
            sqlstr="""SELECT SUM(CASE WHEN s.type='out_invoice' THEN s.discount ELSE -1*s.discount END)
                        FROM(
                            SELECT  CASE WHEN res_partner.resident= 'R'  
                                        THEN (account_invoice_line.quantity * account_invoice_line.discount * (account_invoice_line.price_unit*(account_invoice.sale_rate)))/100
                                        ELSE (account_invoice_line.quantity * account_invoice_line.discount * account_invoice_line.price_unit)/100 
                                    END AS discount, 
                            account_invoice.type 
                            FROM account_invoice_line,account_invoice,res_partner 
                            WHERE  account_invoice.id = account_invoice_line.invoice_id   
                            AND account_invoice_line.partner_id = res_partner.id 
                            AND account_invoice.partner_id = %s                            
                            AND account_invoice.id IN (SELECT distinct(stock_picking.invoice_id) 
                                            FROM stock_picking, account_invoice 
                                            WHERE stock_picking.type_declaration='fin_mois' 
                                            AND stock_picking.invoice_id= account_invoice.id 
                                            AND account_invoice.date_invoice>=%s 
                                            AND account_invoice.date_invoice<=%s 
                                            AND account_invoice.type IN ('out_invoice','out_refund')
                                            AND (account_invoice.state='open' OR account_invoice.state='paid')))s
            """
        self.cr.execute(sqlstr,(var,start_date,end_date,))                    
        res = float(self.cr.fetchone()[0] or 0.0)
        return res

        
class report_facture_globale_partner(osv.AbstractModel):
    _name = 'report.transit_cmc.report_factureglobalepartner'
    _inherit = 'report.abstract_report'
    _template = 'transit_cmc.report_factureglobalepartner'
    _wrapped_report_class = facture_globale_partner