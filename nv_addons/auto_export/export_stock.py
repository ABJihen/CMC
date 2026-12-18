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





class export_stock_value(models.Model):
    _name = "export.stock.value"
    _description = "export stock"
    _auto = False
    
    
    produit = fields.Char('Produit', readonly=True) 
    classe = fields.Char('Classe', readonly=True) 
    categorie = fields.Char('Categorie', readonly=True) 
    valeur_stock_devise_societe = fields.Char('Valeur stock devise societe', readonly=True)    
    cout_revient = fields.Char('Cout revient', readonly=True) 
    quantite = fields.Float('Quantite', readonly=True) 
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'export_stock_value')
        cr.execute("""
            CREATE OR REPLACE view export_stock_value AS (
                SELECT *
                FROM (
                    SELECT 
                        CONCAT('[',pp.default_code,'] ', pt.name) AS produit,    
                        pc1.name AS classe,
                        pcs.resultat AS categorie,
                        ROUND(((( SELECT ip.value_float
                                    FROM ir_property ip
                                    WHERE ip.name = 'standard_price' AND ip.res_id = concat('product.template,', pt.id)
                                    ORDER BY ip.id DESC
                                    LIMIT 1)) * 
                                (( SELECT sum(sq.qty) AS sum
                                    FROM stock_quant sq,stock_location sl
                                    WHERE sq.location_id = sl.id AND sl.usage = 'internal' AND sq.product_id = pp.id)))::numeric, 3) AS valeur_stock_devise_societe,
                        ROUND(( SELECT ip.value_float
                                FROM ir_property ip
                                WHERE ip.name = 'standard_price' AND ip.res_id = concat('product.template,', pt.id)
                                ORDER BY ip.id DESC
                                LIMIT 1)::numeric, 3) AS cout_revient,
                        ( SELECT sum(sq.qty) AS sum
                            FROM stock_quant sq, stock_location sl
                            WHERE sq.location_id = sl.id AND sl.usage = 'internal' AND sq.product_id = pp.id) AS quantite
                    FROM product_product pp
                    LEFT JOIN product_template pt ON pt.id = pp.product_tmpl_id
                    LEFT JOIN (WITH RECURSIVE parcourt_graphe(id, parent_id, profondeur, chemin, boucle, resultat, origin) AS (
                                    SELECT g.id, g.parent_id, 1,
                                      ARRAY[ROW(g.name)],
                                      false,g.name, g.id
                                    FROM product_category g
                                      UNION ALL
                                    SELECT g.id, g.parent_id, sg.profondeur + 1,
                                      chemin || ROW(g.name),
                                      ROW(g.name) = ANY(chemin), concat(g.name,'/' ,resultat), origin
                                    FROM product_category g, parcourt_graphe sg
                                    WHERE g.id = sg.parent_id AND NOT boucle
                                )
                                SELECT * FROM parcourt_graphe where parent_id is null) pcs on pt.categ_id=pcs.origin
                    LEFT JOIN product_category pc1 ON pc1.id = pt.categ_id 
                    WHERE pp.active = true AND pt.type = 'product'
                    )s
                WHERE quantite != 0     
                                        
               )
        """)
    
    @api.model
    def export_stock(self):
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
            self.env.cr.execute('SELECT * from dynamic_copy(%s,%s)', ('export_stock_value', 'VALEUR_STOCK_SOVEPACN_'+str(date)))
            res = self.env.cr.fetchone()[0]                
        return True
    
    
    '''CREATE OR REPLACE FUNCTION public.dynamic_copy(
            tablename text,
            outname text)
          RETURNS void AS
        $BODY$
        BEGIN
          EXECUTE FORMAT('COPY (SELECT * FROM %s) TO ''D:\auto_export\%s.csv'' DELIMITER '';'' CSV HEADER ENCODING ''ISO-8859-1''+',
                          tablename, 
                          outname);
        END
        $BODY$
          LANGUAGE plpgsql VOLATILE
          COST 100;
        ALTER FUNCTION public.dynamic_copy(text, text)
          OWNER TO postgres;'''

    