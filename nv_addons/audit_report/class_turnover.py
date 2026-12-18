# -*- coding: utf-8 -*-
# Copyright 2009-2017 Noviat.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from openerp import models, api, tools, fields, api, _
from datetime import datetime
import openerp.addons.decimal_precision as dp
# from openerp.addons.report_xls.utils import _render

class get_class_turnover(models.Model):
    _name = "get.class.turnover"
    _description = "get.class.turnover"
    _auto = False
        
      
    def init(self, cr):
        cr.execute("""
            CREATE OR REPLACE FUNCTION get_class_turnover(IN sdate date, IN fdate date)
              RETURNS TABLE(rsoc character varying, rdate date, rpartner character varying, rgroupe character varying, rclasse character varying,rcateg character varying,
                        rproduct character varying, rturnover double precision, rcc_turnover double precision, rmonth integer,ryear integer) AS
            $BODY$
             
             BEGIN
                return query
                    SELECT *
                        FROM dblink('host=192.168.0.215  port=5434 user=userdb password=db4user dbname=CMC', 
                            'SELECT * FROM report_category_turnover_consolide
                                 ') 
                        AS t1(soc character varying, cdate date, partner character varying, groupe character varying, classe character varying,categ character varying,
                                product character varying, turnover double precision, cc_turnover double precision, month integer,year integer)
               
                    UNION
                    
                    SELECT *
                        FROM dblink('host=192.168.0.210  port=5432 user=userdb password=db4user dbname=SOVEPAC_NEGOCE', 
                            'SELECT * FROM report_category_turnover_consolide
                                 ') 
                        AS t1(soc character varying, cdate date, partner character varying, groupe character varying, classe character varying,categ character varying,
                                product character varying, turnover double precision, cc_turnover double precision, month integer,year integer)
                        
                    
                    UNION
                
                    SELECT *
                        FROM dblink('host=41.231.229.4  port=8432 user=userdb password=db4user dbname=CMC_NEGOCE', 
                            'SELECT * FROM report_category_turnover_consolide
                                 ') 
                        AS t1(soc character varying, cdate date, partner character varying, groupe character varying, classe character varying,categ character varying,
                                product character varying, turnover double precision, cc_turnover double precision, month integer,year integer)
               
                    UNION
                                    
                    SELECT *
                        FROM dblink('host=192.168.0.211  port=5432 user=userdb password=db4user dbname=ADT_V8', 
                            'SELECT * FROM report_category_turnover_consolide
                                 ') 
                        AS t1(soc character varying, cdate date, partner character varying, groupe character varying, classe character varying,categ character varying,
                                product character varying, turnover double precision, cc_turnover double precision, month integer,year integer)
               
                    UNION
                
                    SELECT *
                        FROM dblink('host=41.231.229.9  port=8432 user=userdb password=db4user dbname=SPTI', 
                            'SELECT * FROM report_category_turnover_consolide
                                 ') 
                        AS t1(soc character varying, cdate date, partner character varying, groupe character varying, classe character varying,categ character varying,
                                product character varying, turnover double precision, cc_turnover double precision, month integer,year integer)
                    
                    UNION
                
                    SELECT *
                        FROM dblink('host=41.231.229.9  port=8434 user=crmdb password=db4crm dbname=SFEI', 
                            'SELECT * FROM report_category_turnover_consolide
                                 ') 
                        AS t1(soc character varying, cdate date, partner character varying, groupe character varying, classe character varying,categ character varying,
                                product character varying, turnover double precision, cc_turnover double precision, month integer,year integer)
                    
                     UNION
                
                    SELECT *
                        FROM dblink('host=41.231.229.9  port=8434 user=crmdb password=db4crm dbname=SET', 
                            'SELECT * FROM report_category_turnover_consolide
                                 ') 
                        AS t1(soc character varying, cdate date, partner character varying, groupe character varying, classe character varying,categ character varying,
                                product character varying, turnover double precision, cc_turnover double precision, month integer,year integer)
               
                ;
            
            END;
            $BODY$
              LANGUAGE plpgsql VOLATILE
              COST 100
              ROWS 1000;
            ALTER FUNCTION get_class_turnover(date,date)
              OWNER TO postgres;
              
        """)





