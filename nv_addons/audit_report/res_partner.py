# -*- coding: utf-8 -*-
# Copyright 2009-2017 Noviat.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from openerp import models, api, tools, fields, api, _
from datetime import datetime
import openerp.addons.decimal_precision as dp
# from openerp.addons.report_xls.utils import _render

class res_partner_consolide(models.Model):
    _name = "res.partner.conlolide"
    _description = "res.partner.consolide"
    _auto = False
          
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'res_partner_consolide')
        cr.execute("""
            CREATE OR REPLACE view res_partner_consolide AS (
                SELECT t1.name
                FROM 
                    /* CMC */
                    dblink('host=192.168.0.215  port=5434 user=crmdb password=db4crm dbname=CMC'::text, 
                        'SELECT ''CMC'' AS soc, name, tax_number FROM res_partner WHERE is_company=True AND customer=True'::text) 
                        t1(soc character varying, name character varying, tax_number character varying)
                UNION
                SELECT t1.name    
                FROM 
                    /* SOVEPAC NEGOCE */
                    dblink('host=192.168.0.210  port=5432 user=crmdb password=db4crm dbname=SOVEPAC_NEGOCE'::text, 
                        'SELECT ''SOVEPAC N'' AS soc, name, tax_number FROM res_partner WHERE is_company=True AND customer=True'::text) 
                        t1(soc character varying, name character varying, tax_number character varying)
                UNION
                SELECT t1.name    
                FROM 
                    /* CMC NEGOCE */
                    dblink('host=41.231.229.4  port=8432 user=crmdb password=db4crm dbname=CMC_NEGOCE'::text, 
                        'SELECT ''CMC N'' AS soc, name, tax_number FROM res_partner WHERE is_company=True AND customer=True'::text) 
                        t1(soc character varying, name character varying, tax_number character varying)
                UNION
                SELECT t1.name    
                FROM 
                    /* SPTI */
                    dblink('host=41.231.229.9  port=8432 user=crmdb password=db4crm dbname=SPTI'::text, 
                        'SELECT ''SPTI'' AS soc, name, tax_number FROM res_partner WHERE is_company=True AND customer=True'::text) 
                        t1(soc character varying, name character varying, tax_number character varying)
                UNION
                SELECT t1.name    
                FROM 
                    /* ADT */
                    dblink('host=192.168.0.211  port=5432 user=crmdb password=db4crm dbname=ADT_V8'::text, 
                        'SELECT ''ADT'' AS soc, name, tax_number FROM res_partner WHERE is_company=True AND customer=True'::text) 
                        t1(soc character varying, name character varying, tax_number character varying)
                UNION
                SELECT t1.name    
                FROM 
                    /* SFEI */
                    dblink('host=41.231.229.9  port=8434 user=crmdb password=db4crm dbname=SFEI'::text, 
                        'SELECT ''SFEI'' AS soc, name, tax_number FROM res_partner WHERE is_company=True AND customer=True'::text) 
                        t1(soc character varying, name character varying, tax_number character varying)
                UNION
                SELECT t1.name    
                FROM 
                    /* SET */
                    dblink('host=41.231.229.9  port=8434 user=crmdb password=db4crm dbname=SET'::text, 
                        'SELECT ''SET'' AS soc, name, tax_number FROM res_partner WHERE is_company=True AND customer=True'::text) 
                        t1(soc character varying, name character varying, tax_number character varying)
                
                ORDER BY name
               )
        """)





class ResPartner(models.Model):
    _inherit = 'res.partner'

   

    @api.model
    def _xls_arap_overview_fields(self):
        """
        change list in custom module to add/drop columns or change order
        of the partner summary table
        """
        return [
               'rsoc',
                'rdate',                        
                'rpartner',
                'rgroupe',
                'rclasse',
                'rcateg',
                'rproduct',
                'rturnover',
                'rcc_turnover',
                'rmonth',
                'ryear'
            # 'partner_id'
        ]

    @api.model
    def _xls_arap_class_fields(self):
        """
        change list in custom module to add/drop columns or change order
        of the partner summary table
        """
        return [
                'rclasse',
                'last2_ccturnover_hg',
                'last2_ccturnover_g',
                'last_ccturnover_hg',
                'last_ccturnover_g',
                'cur_ccturnover_hg',
                'cur_ccturnover_g',
                'total_ccturnover'
            # 'partner_id'
        ]

    @api.model
    def _xls_arap_head_fields(self):
        """
        change list in custom module to add/drop columns or change order
        of the partner summary table
        """
        return [
                'rclasse',
                'last2_year',
                'last_year',
                'cur_year',
                'total_ccturnover'
                
            # 'partner_id'
        ]
        
    @api.model
    def _xls_arap_partner_fields(self):
        """
        change list in custom module to add/drop columns or change order
        of the partner summary table
        """
        return [
                'rpartner',
                'last2_turnover_hg',
                'last_turnover_hg',
                'cur_turnover_hg',
                'total_turnover_hg'
                
            # 'partner_id'
        ]

    @api.model
    def _xls_arap_overview_template(self):
        """
        Template updates, e.g.

        my_change = {
            'partner_id': {
                'header': [1, 20, 'text', _('Partner ID')],
                'lines': [1, 0, 'text', _render("p['partner_id']")],
                'totals': [1, 0, 'text', None]},
        }
        return my_change
        """
        return {}

    