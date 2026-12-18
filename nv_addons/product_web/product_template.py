# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys
from datetime import date, timedelta
reload(sys)
sys.setdefaultencoding("utf-8")
import logging
logging.basicConfig(level=logging.exception)
_logger = logging.getLogger(__name__)
from openerp.tools.float_utils import float_round




class product_template(models.Model):
    _inherit = "product.template"
    
    @api.model
    def create(self, vals):
        margin_web = int(self.env['ir.config_parameter'].get_param('margin_web'))
        vals['web_description']=vals['name']
        #_logger.info('vals :%s', vals )
        if 'currency_list_price' in vals:
            vals['web_price']=vals['currency_list_price']
        #self.prod_id=mrp_orders
        return super(product_template, self).create(vals)
    
    '''@api.multi
    def write(self, vals): 
        #_logger.info('VALS 1 :%s',vals) 
        margin_web = int(self.env['ir.config_parameter'].get_param('margin_web'))
        if 'currency_list_price' in vals:
            vals['web_price']=round(vals['currency_list_price'] + ((vals['currency_list_price']*margin_web)/100),2)
        return super(product_template, self).write(vals)'''
 
    web_description = fields.Char(string='Web Description')
    web_price = fields.Float(string='Web Price', track_visibility='onchange')
    most_sold = fields.Boolean(string='Most Sold')
    
    