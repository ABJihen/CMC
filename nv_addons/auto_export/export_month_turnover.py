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





class export_month_turnover(models.Model):
    _name = "export.month.turnover"
    _description = "export month turnover"
    _auto = False
    
    
    societe = fields.Char('SOCIETE', readonly=True) 
    date = fields.Char('DATE', readonly=True) 
    client = fields.Char('CLIENT', readonly=True) 
    g_hg = fields.Char('GROUPE/HORS GROUPE', readonly=True) 
    etat = fields.Char('ETAT', readonly=True) 
    groupe = fields.Char('GROUPE', readonly=True)
    chiffre_eur = fields.Char('CHIFFRE EUR', readonly=True)
    chiffre_tnd = fields.Char('CHIFFRE TND', readonly=True) 
    mois = fields.Float('MOIS', readonly=True) 
    annee = fields.Float('ANNEE', readonly=True) 
    
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'export_month_turnover')
        cr.execute("""
            CREATE OR REPLACE view export_month_turnover AS (
                SELECT
                    'CMC'::varchar AS SOCIETE,
                    i.date AS DATE,
                    p.name AS CLIENT,
                    CASE WHEN p1.name IN ('CMC') THEN 'Groupe' ELSE 'Hors Groupe' END AS G_HG,
                    s.name AS ETAT,
                    p1.name AS GROUPE,
                    ROUND(SUM(i.amount_total),2) AS CHIFFRE_EUR,
                    ROUND(SUM(i.cc_amount_total),3) AS CHIFFRE_TND,
                    CASE 
                        WHEN to_char(date_trunc('day', i.date), 'MM')='01' THEN 'Janvier'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='02' THEN 'Février'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='03' THEN 'Mars'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='04' THEN 'Avril'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='05' THEN 'Mai'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='06' THEN 'Juin'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='07' THEN 'Juillet'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='08' THEN 'Août'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='09' THEN 'Septembre'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='10' THEN 'Octobre'
                        WHEN to_char(date_trunc('day', i.date), 'MM')='11' THEN 'Novembre'
                        ELSE 'Decembre' END AS MOIS,
                    to_char(date_trunc('day', i.date), 'YYYY') AS ANNEE
                       
                   FROM report_invoice_refund i
                   LEFT JOIN res_partner p ON p.id = i.partner_id
                   LEFT JOIN res_partner p1 ON p1.id = p.group_id 
                   LEFT JOIN res_country_state s ON s.id = p.state_id 
                    
                   WHERE to_char(date_trunc('day', i.date), 'YYYY') = to_char(date_trunc('day', CURRENT_DATE), 'YYYY')
                   AND to_char(date_trunc('day', i.date), 'MM') = to_char(date_trunc('day', CURRENT_DATE), 'MM')
                   AND (i.type = ANY (ARRAY['out_invoice', 'out_refund'])) 
                   AND (i.state <> ALL (ARRAY['draft', 'cancel']))
                   GROUP BY i.amount_total, p.name, i.date, s.name, p1.name
                   ORDER BY i.date   
                                        
               )
        """)
    
    @api.model
    def export_monthly_turnover(self):
        #SELECT dynamiccopy(, CONCAT('STOCK_CMC_',to_char(current_date ,'dd-mm-yyyy')));

        #_logger.info('date: %s', str(date.today()))
        now = datetime.now()
        default=now + relativedelta(months=+1, day=1, days=-1)
        end_month_date=default.strftime("%m-%d-%Y")      
        today = now.strftime("%m-%d-%Y")
        date=now.strftime("%d-%m-%Y")
        _logger.info('date: %s', date)
        _logger.info('today: %s', today)
        _logger.info('end_month_date: %s', end_month_date)
        if end_month_date==today:
            _logger.info('default: %s', end_month_date)
            _logger.info('date: %s', today)
            self.env.cr.execute('SELECT * from dynamic_copy(%s,%s)', ('export_month_turnover', 'CHIFFRE_AFFAIRE_MOIS_SOVEPACN_'+str(date)))
            res = self.env.cr.fetchone()[0]                
        return True
    