# -*- encoding: utf-8 -*-
import datetime
import logging

from openerp import fields, models, api, _
from openerp.exceptions import ValidationError
import openerp.addons.decimal_precision as dp
from openerp.exceptions import Warning
from openerp.osv import osv
from openerp.tools import float_compare
from Tkconstants import ON

_logger = logging.getLogger(__name__)

# from openerp.tools import float_round
# models.TransientModel


    
    
class sale_order_line(models.Model):
    _name = "sale.order.line"
    _inherit = ["sale.order.line"]
    
    
    @api.multi
    @api.depends('discount')
    def _get_discount_amount(self):
        for line in self:
            #_logger.info('Result: %s', line.discount)
            #_logger.info('Result: %s', line.price_unit)
            #_logger.info('Result: %s', line.product_uos_qty)
            #_logger.info('Result: %s', (line.product_uos_qty*line.price_unit)*(line.discount/100))
            if line.discount>0:
                line.discount_amt=(line.product_uos_qty*line.price_unit)*(line.discount/100)
        
    
    discount_amt=fields.Float(String="Discount Amount", compute='_get_discount_amount', digits=dp.get_precision('Product Price'))