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

from datetime import datetime, date, timedelta
from openerp import models, tools, fields, api, _
from dateutil.relativedelta import relativedelta
import openerp.addons.decimal_precision as dp
import logging
_logger = logging.getLogger(__name__)





class export_sale_margin(models.Model):
    _name = "export.sale.margin"
    _description = "export sale margin"
    _auto = False
    
    
    societe = fields.Char('SOCIETE', readonly=True) 
    date = fields.Char('DATE', readonly=True) 
    ref_facture= fields.Char('REF_FACTURE', readonly=True) 
    partenaire = fields.Char('PARTENAIRE', readonly=True) 
    groupe_horsgroupe = fields.Char('GROUPE_HORSGROUPE', readonly=True) 
    categorie = fields.Char('CATEGORIE', readonly=True) 
    produit = fields.Char('PRODUIT', readonly=True)    
    prix_vente = fields.Char('PRIX VENTE', readonly=True)
    prix_liste = fields.Char('PRIX_LISTE', readonly=True)
    prix_revient = fields.Char('PRIX_REVIENT', readonly=True)
    cout_revient = fields.Char('COUT_REVIENT', readonly=True)
    quantite_vendue = fields.Char('QUANTITE_VENDUE', readonly=True)
    total_vente = fields.Char('TOTAL_VENTE', readonly=True)
    total_achat = fields.Char('TOTAL_ACHAT', readonly=True)
    dernieer_prix_achat = fields.Char('DERNIER_PRIX_ACHAT', readonly=True)
    dernier_cout_achat = fields.Char('DERNIER_COUT_ACHAT', readonly=True)
    commercial = fields.Char('COMMERCIAL', readonly=True)
    fournisseur = fields.Char('FOURNISSEUR', readonly=True)
    marge = fields.Char('MARGE', readonly=True) 
    mois = fields.Float('MOIS', readonly=True) 
    annee = fields.Float('ANNEE', readonly=True) 
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'export_sale_margin')
        cr.execute("""
            CREATE OR REPLACE view export_sale_margin AS (
                SELECT 
                    'CMC'::varchar AS SOCIETE,
                    s.date AS date,
                    s.ref_facture AS REF_FACTURE,
                    s.client AS PARTENAIRE,
                    s.G_HG AS GROUPE_HORSGROUPE,    
                    s.classe AS CLASSE,
                    s.categ_id AS CATEGORIE,
                    s.produit AS PRODUIT,
                    s.sale_price AS PRIX_VENTE,
                    s.list_price AS PRIX_LISTE,
                    s.standard_price AS PRIX_REVIENT,
                    s.cost_price AS COUT_REVIENT,
                    s.sale_quantity AS QUANTITE_VENDUE,
                    s.sale_total AS TOTAL_VENTE,
                    s.cost_total AS TOTAL_ACHAT,
                    s1.last_price_purchase AS DERNIER_PRIX_ACHAT,    
                    s1.prix_revient_unitaire AS DERNIER_COUT_ACHAT,
                    p1.name AS COMMERCIAL,
                    p.name AS FOURNISSEUR,
                    s.margin AS MARGE,
                    CASE 
                                WHEN to_char(date_trunc('day', s.date), 'MM')='01' THEN 'Janvier'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='02' THEN 'Février'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='03' THEN 'Mars'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='04' THEN 'Avril'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='05' THEN 'Mai'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='06' THEN 'Juin'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='07' THEN 'Juillet'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='08' THEN 'Août'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='09' THEN 'Septembre'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='10' THEN 'Octobre'
                                WHEN to_char(date_trunc('day', s.date), 'MM')='11' THEN 'Novembre'
                                ELSE 'Decembre' END AS MOIS,
                        to_char(date_trunc('day', s.date), 'YYYY') AS ANNEE
                    
                    
                FROM
                    (    SELECT 
                            i.date_invoice AS date,
                            i.number AS REF_FACTURE,
                            p.name AS CLIENT,
                            CASE WHEN p1.name IN ('CMC') THEN 'Groupe' ELSE 'Hors Groupe' END AS G_HG,
                            CASE WHEN pp.default_code  is not null THEN 
                                CASE WHEN it.value is not null THEN
                                    CONCAT('[',pp.default_code,'] ',it.value)
                                ELSE CONCAT('[',pp.default_code,'] ',pp.name_template) END
                            ELSE '' END AS PRODUIT,
                            l.product_id AS product_id,
                            pc.name AS CLASSE,
                            pcs.resultat AS categ_id,
                            ROUND(pt.currency_list_price * sale_rate,3) AS list_price,
                            ROUND(l.price_unit * (1 - l.discount / 100) * sale_rate, 3) AS sale_price,
                            ROUND(pt.purchase_cost_price, 3) AS cost_price,
                            ROUND(ir.value_float::numeric, 3) AS standard_price,
                            rel.salesman_id AS salesman_id,
                            CASE WHEN i.type IN ('out_invoice') THEN l.quantity ELSE -1*l.quantity END AS sale_quantity,
                            CASE WHEN i.type IN ('out_invoice') THEN ROUND(l.price_unit * (1 - l.discount / 100) * l.quantity * (i.cc_amount_total /i.amount_total),3) ELSE ROUND(-1*l.price_unit * (1 - l.discount / 100) * l.quantity * (i.cc_amount_total /i.amount_total),3) END AS sale_total,
                            CASE WHEN i.type IN ('out_invoice') THEN ROUND(NULLIF(pt.purchase_cost_price, 0) * l.quantity,3) ELSE ROUND(-1*NULLIF(pt.purchase_cost_price, 0) * l.quantity,3) END AS cost_total,   
                            ROUND((l.price_unit * (1 - l.discount / 100) * l.quantity * (i.cc_amount_total /i.amount_total) / (NULLIF(pt.purchase_cost_price, 0) * NULLIF(l.quantity, 0)) - 1) * 100,2) AS margin
                        FROM account_invoice_line l
                        LEFT JOIN account_invoice i ON l.invoice_id = i.id 
                        LEFT JOIN res_partner p ON p.id = i.partner_id
                        LEFT JOIN res_partner p1 ON p1.id = p.group_id
                        LEFT JOIN product_product pp ON l.product_id = pp.id
                        LEFT JOIN product_template pt ON pt.id = pp.product_tmpl_id
                        LEFT JOIN ir_translation it ON  it.res_id=pt.id AND it.src=pt.name
                        LEFT JOIN (WITH RECURSIVE parcourt_graphe(id, parent_id, profondeur, chemin, boucle, resultat, origin) AS (
                                    SELECT g.id, g.parent_id, 1,ARRAY[ROW(g.name)],false,g.name, g.id
                                    FROM product_category g
                                UNION ALL
                                    SELECT g.id, g.parent_id, sg.profondeur + 1, chemin || ROW(g.name),ROW(g.name) = ANY(chemin), concat(g.name,'/' ,resultat), origin
                                    FROM product_category g, parcourt_graphe sg
                                    WHERE g.id = sg.parent_id AND NOT boucle
                                    )
                                SELECT * FROM parcourt_graphe where parent_id is null) pcs on pt.categ_id=pcs.origin
                        LEFT JOIN product_category pc ON pc.id = pt.classe 
                        LEFT JOIN partner_categ_rel rel ON rel.partner_id=i.partner_id  and rel.categ_id=pt.classe 
                        LEFT JOIN ir_property ir ON ir.id=(SELECT id FROM ir_property WHERE res_id = CONCAT('product.template,',pp.product_tmpl_id) AND name='standard_price' ORDER BY id DESC LIMIT 1)
                        WHERE to_char(date_trunc('day', i.date_invoice), 'YYYY') = to_char(date_trunc('day', CURRENT_DATE), 'YYYY')
                        AND to_char(date_trunc('day', i.date_invoice), 'MM') = to_char(date_trunc('day', CURRENT_DATE), 'MM')
                        AND i.type = ANY (ARRAY['out_invoice', 'out_refund'])    
                        AND (i.state <> ALL (ARRAY['draft', 'cancel']))
                    )s
                
                    LEFT JOIN res_partner p1 ON p1.id=s.salesman_id
                
                    LEFT JOIN
                    (    SELECT ip.partner_id, il.prix_revient_unitaire, il.product_id,
                                (SELECT ((il.price_unit * (1-(il.discount /100)) * (u.factor/( CASE WHEN ( select psu.factor from product_template ptd, product_product prd, product_uom psu
                                WHERE prd.id=il.product_id and prd.product_tmpl_id=ptd.id and ptd.uom_id=psu.id )=0 THEN 1 END ) ) * ip.rate) )) AS last_price_purchase
                        FROM account_invoice_line il,account_invoice ip, product_uom u,
                                (SELECT max(il.id) as id
                                FROM account_invoice_line il, account_invoice ip,
                                    (SELECT max(ip.date_invoice) AS last_date, il.product_id 
                                    FROM account_invoice_line il,account_invoice ip WHERE ip.id=il.invoice_id AND ip.type = 'in_invoice' AND (ip.state <> ALL (ARRAY['draft', 'cancel']))
                                    GROUP BY il.product_id) sub 
                                WHERE ip.id=il.invoice_id
                                AND il.product_id =  sub.product_id
                                AND  ip.date_invoice=sub.last_date
                                GROUP BY il.product_id
                                ORDER BY il.product_id
                                )s
                        WHERE il.invoice_id = ip.id AND ip.type = 'in_invoice' AND (ip.state <> ALL (ARRAY['draft', 'cancel'])) 
                        AND il.id=s.id
                        AND u.id = il.uos_id
                    )s1
                
                    LEFT JOIN res_partner p ON p.id=s1.partner_id
                    
                ON s.product_id=s1.product_id 
                                        
               )
        """)
    
    @api.model
    def export_sale_margin(self):
        #SELECT dynamiccopy(, CONCAT('STOCK_CMC_',to_char(current_date ,'dd-mm-yyyy')));

        #_logger.info('date: %s', str(date.today()))
        now = datetime.now()
        default=now + relativedelta(months=+1, day=1, days=-1)
        end_month_date=default.strftime("%m-%d-%Y")      
        today = now.strftime("%m-%d-%Y")
        date=now.strftime("%d-%m-%Y")
        #_logger.info('date: %s', date)
        #_logger.info('today: %s', today)
        #_logger.info('end_month_date: %s', end_month_date)
        if end_month_date==today:
            #_logger.info('default: %s', end_month_date)
            #_logger.info('date: %s', today)
            self.env.cr.execute('SELECT * from dynamic_copy(%s,%s)', ('export_sale_margin', 'MARGE_VENTES_SOVEPACN_'+str(date)))
            res = self.env.cr.fetchone()[0]                
        return True
    