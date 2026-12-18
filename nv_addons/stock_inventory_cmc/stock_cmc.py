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

from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)




class stock_inventory_line(osv.osv):
    _name = "stock.inventory.line"
    _inherit="stock.inventory.line"
    
    product_barcode= fields.Char("Barcode")
    product_id_copy= fields.Many2one('product.product', 'Product',related='product_id')
    
    
    
    def onchange_barcode(self,cr, uid, ids, product_id=False, product_barcode=False):
        _logger.info("BARCODE : %s", product_barcode)
        _logger.info("PRODUCT : %s", product_id)
        if product_barcode:
            product = self.pool.get('product.product').search(cr, uid,[('baracode_cmc','=', product_barcode)], context=None)
            if not product:
                raise osv.except_osv(_('Error!'), _('Can\'t find any product with this barcode.'))
            _logger.info("PRODUCT : %s", product[0])
            product_id=product[0]
            #self.onchange_createline(cr, uid, ids, location_id=False, product_id=False, uom_id=False, package_id=False, prod_lot_id=False, partner_id=False, company_id=False, context=None)
            return {'value': {'product_id': product[0]}}
        
    def create(self, cr, uid, values, context=None):
        product_obj = self.pool.get('product.product')
        dom = [('product_id', '=', values.get('product_id')), ('inventory_id.state', '=', 'confirm'),
               ('location_id', '=', values.get('location_id')), ('partner_id', '=', values.get('partner_id')),
               ('package_id', '=', values.get('package_id')), ('prod_lot_id', '=', values.get('prod_lot_id'))]
        res = self.search(cr, uid, dom, context=context)
        if res:
            location = self.pool['stock.location'].browse(cr, uid, values.get('location_id'), context=context)
            product = product_obj.browse(cr, uid, values.get('product_id'), context=context)
            raise Warning(_("You cannot have two inventory adjustements in state 'in Progess' with the same product(%s), same location(%s), same package, same owner and same lot. Please first validate the first inventory adjustement with this product before creating another one.") % (product.default_code, location.name))
        return super(stock_inventory_line, self).create(cr, uid, values, context=context)
            
    
