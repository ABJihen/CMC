## -*- coding: utf-8 -*-

from openerp import models, exceptions,fields, osv, api, _
import openerp.addons.decimal_precision as dp
from openerp.osv import osv
from openerp.tools.float_utils import float_compare, float_round
from openerp.tools import DEFAULT_SERVER_DATETIME_FORMAT, DEFAULT_SERVER_DATE_FORMAT
import openerp

import time
from openerp import SUPERUSER_ID
from openerp import _
import math


from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)




class sale_order_line(osv.osv):
    _inherit = 'sale.order.line'
    
    
    
    def onchange_price_unit(self, cr, uid, ids, price_unit, context=None): 
        '''if ids:
            line=self.pool.get('sale.order.line').browse(cr, uid, ids[0], context=context)   
            _logger.info("get_precision : %s", line)
            _logger.info("get_precision : %s", line.order_id.currency_id.name)
            parameter_obj = self.pool.get('ir.config_parameter')
            currencies = parameter_obj.get_param(cr, uid, 'descimal_currency').encode('ascii')
            currency = currencies.split(',')'''
            # TDE NOTE: not sure the aded 'if dtype' is valid
        #if line.order_id and currencies and line.order_id.currency_id.name in currency:
        parameter_obj = self.pool.get('ir.config_parameter')
        decimals = int(parameter_obj.get_param(cr, uid, 'multiplier'))
        rounding = parameter_obj.get_param(cr, uid, 'rounding')
        #_logger.info("_columns : %s", self._columns)

        if rounding=='Yes' and price_unit > 0:
            #_logger.info("get_precision : %s", price_unit)
            multiplier = 10 ** decimals
            price_unit=round(math.ceil(price_unit * multiplier) / multiplier, decimals)
            #_logger.info("get_precision : %s", price_unit)
        return {'value': {'price_unit': price_unit, 'price_unit_copy': price_unit}}
        
        #OldProduct = self.product_id_new.id
        #self.product_id_new = self.product_id.id
        #self.product_id_old = OldProduct
    
    #price_unit=fields.Float('Unit Price1', required=False, digits= get_precision, readonly=True, states={'draft': [('readonly', False)]})
    
    
    '''dp.get_precision('Product Price')'''
    