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

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp


class product_class(models.Model):
    _name = "product.class"
    _description = "Product Class"
    _auto = False
            
      
    def init(self, cr):
        tools.drop_view_if_exists(cr, 'product_class')
        cr.execute("""
            CREATE OR REPLACE view product_class AS (
                SELECT UPPER(t1.classe) AS classe
                   FROM dblink('host=192.168.0.215  port=5434 user=crmdb password=db4crm dbname=CMC'::text, 'SELECT pc.name AS classe FROM product_category pc WHERE pc.classe=True '::text) t1(classe character varying)
                UNION
                 SELECT UPPER(t1.classe) AS classe
                   FROM dblink('host=192.168.0.210  port=5432 user=crmdb password=db4crm dbname=SOVEPAC_NEGOCE'::text, 'SELECT pc.name AS classe FROM product_category pc WHERE pc.classe=True '::text) t1(classe character varying)
                UNION
                 SELECT UPPER(t1.classe) AS classe
                   FROM dblink('host=41.231.229.4  port=8432 user=crmdb password=db4crm dbname=CMC_NEGOCE'::text, 'SELECT pc.name AS classe FROM product_category pc WHERE pc.classe=True '::text) t1(classe character varying)
                UNION
                 SELECT UPPER(t1.classe) AS classe
                   FROM dblink('host=41.231.229.9  port=8432 user=crmdb password=db4crm dbname=SPTI'::text, 'SELECT pc.name AS classe FROM product_category pc WHERE pc.classe=True '::text) t1(classe character varying)
                UNION
                 SELECT UPPER(t1.classe) AS classe
                   FROM dblink('host=41.231.229.9  port=8434 user=crmdb password=db4crm dbname=SFEI'::text, 'SELECT pc.name AS classe FROM product_category pc WHERE pc.is_class=True '::text) t1(classe character varying)
                UNION
                 SELECT UPPER(t1.classe) AS classe
                   FROM dblink('host=41.231.229.9  port=8434 user=crmdb password=db4crm dbname=SET'::text, 'SELECT pc.name AS classe FROM product_category pc WHERE pc.is_class=True '::text) t1(classe character varying)
                UNION
                 SELECT UPPER(t1.classe) AS classe
                   FROM dblink('host=192.168.0.211  port=5432 user=crmdb password=db4crm dbname=ADT_V8'::text, 'SELECT pc.name AS classe FROM product_category pc WHERE pc.classe=True '::text) t1(classe character varying)
                ORDER BY classe
               )
        """)






    
    
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
