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





class export_category_turnover(models.Model):
    _name = "export.category.turnover"
    _description = "export category turnover"
    _auto = False
    
    
    societe = fields.Char('SOCIETE', readonly=True) 
    date = fields.Char('DATE', readonly=True) 
    client = fields.Char('CLIENT', readonly=True) 
    groupe = fields.Char('GROUPE', readonly=True)
    g_hg = fields.Char('GROUPE/HORS GROUPE', readonly=True) 
    etat = fields.Char('ETAT', readonly=True) 
    classe = fields.Char('CLASSE', readonly=True) 
    categorie = fields.Char('CATEGORIE', readonly=True) 
    produit = fields.Char('PRODUIT', readonly=True)    
    chiffre_eur = fields.Char('CHIFFRE EUR', readonly=True)
    chiffre_tnd = fields.Char('CHIFFRE TND', readonly=True) 
    mois = fields.Float('MOIS', readonly=True) 
    annee = fields.Float('ANNEE', readonly=True) 
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'export_category_turnover')
        cr.execute("""
            CREATE OR REPLACE view export_category_turnover AS (
                SELECT
                    SOCIETE,
                    DATE,
                    CLIENT,
                    GROUPE,
                    G_HG,
                    ETAT,
                    CLASSE,
                    CATEGORIE,
                    PRODUIT,
                    SUM(CHIFFRE_EUR) AS CHIFFRE_EUR,
                    SUM(CHIFFRE_TND) AS CHIFFRE_TND,
                    MOIS,
                    ANNEE
                FROM (
                    SELECT  
                        'CMC'::varchar AS SOCIETE,
                        l.date AS DATE,
                        p.name AS CLIENT,
                        p1.name AS GROUPE,
                        CASE WHEN p1.name IN ('CMC') THEN 'Groupe' ELSE 'Hors Groupe' END AS G_HG,
                        s.name AS ETAT,
                        pc.name AS CLASSE,
                        pcs.resultat AS CATEGORIE,      
                        l.type,   
                        CASE WHEN pp.default_code  is not null THEN 
                            CASE WHEN it.value is not null THEN
                                CONCAT('[',pp.default_code,'] ',it.value)
                            ELSE CONCAT('[',pp.default_code,'] ',pp.name_template) END
                        ELSE '' END AS PRODUIT,
                        ROUND(l.subtotal,2) AS CHIFFRE_EUR,
                        ROUND(l.subtotal * l.sale_rate, 3) AS CHIFFRE_TND,    
                        
                        CASE 
                            WHEN to_char(date_trunc('day', l.date), 'MM')='01' THEN 'Janvier'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='02' THEN 'Février'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='03' THEN 'Mars'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='04' THEN 'Avril'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='05' THEN 'Mai'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='06' THEN 'Juin'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='07' THEN 'Juillet'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='08' THEN 'Août'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='09' THEN 'Septembre'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='10' THEN 'Octobre'
                            WHEN to_char(date_trunc('day', l.date), 'MM')='11' THEN 'Novembre'
                            ELSE 'Decembre' END AS MOIS,
                        to_char(date_trunc('day', l.date), 'YYYY') AS ANNEE
                
                    FROM line_invoice_refund l
                    LEFT JOIN stock_move m ON m.invoice_line_id = l.id
                    LEFT JOIN product_product pp ON l.product_id = pp.id
                    LEFT JOIN product_template pt ON pt.id = pp.product_tmpl_id
                    LEFT JOIN ir_translation it ON  it.res_id=pt.id AND it.src=pt.name                
                    LEFT JOIN (WITH RECURSIVE parcourt_graphe(id, parent_id, profondeur, chemin, boucle, resultat, origin) AS (
                            SELECT g.id, g.parent_id, 1, ARRAY[ROW(g.name)], false,g.name, g.id
                            FROM product_category g
                              UNION ALL
                            SELECT g.id, g.parent_id, sg.profondeur + 1, chemin || ROW(g.name), ROW(g.name) = ANY(chemin), concat(g.name,'/' ,resultat), origin
                            FROM product_category g, parcourt_graphe sg
                            WHERE g.id = sg.parent_id AND NOT boucle
                        )
                        SELECT * FROM parcourt_graphe where parent_id is null) pcs on pt.categ_id=pcs.origin
                    LEFT JOIN product_category pc ON pc.id = pt.classe                  
                    LEFT JOIN res_partner p ON p.id = l.partner_id
                    LEFT JOIN res_partner p1 ON p1.id = p.group_id 
                    LEFT JOIN res_country_state s ON s.id = p.state_id 
                
                    WHERE to_char(date_trunc('day', l.date), 'YYYY') = to_char(date_trunc('day', CURRENT_DATE), 'YYYY')
                    AND to_char(date_trunc('day', l.date), 'MM') = to_char(date_trunc('day', CURRENT_DATE), 'MM')
                    AND (l.type = ANY (ARRAY['out_invoice', 'out_refund'])) 
                    AND (l.state <> ALL (ARRAY['draft', 'cancel']))
                               
                    ORDER BY p.name,l.product_id 
                    ) s
                
                GROUP BY SOCIETE, DATE, CLIENT, GROUPE, G_HG, ETAT, CLASSE, CATEGORIE, PRODUIT, MOIS, ANNEE   
                                        
               )
        """)
    
    @api.model
    def export_category_turnover(self):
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
            self.env.cr.execute('SELECT * from dynamic_copy(%s,%s)', ('export_category_turnover', 'CHIFFRE_AFFAIRE_CATEGORIE_SOVEPACN_'+str(date)))
            res = self.env.cr.fetchone()[0]                
        return True
    