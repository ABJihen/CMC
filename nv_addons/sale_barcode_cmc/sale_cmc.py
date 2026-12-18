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




class sale_order_line(osv.osv):
    _name = "sale.order.line"
    _inherit="sale.order.line"
    
    product_barcode= fields.Char("Barcode")
    product_id_copy= fields.Many2one('product.product', 'Product',related='product_id')
    
    
    
    def onchange_barcode(self,cr, uid, ids, product_id=False, product_barcode=False):
        #_logger.info("BARCODE : %s", product_barcode)
        #_logger.info("PRODUCT : %s", product_id)
        if product_barcode:
            product = self.pool.get('product.product').search(cr, uid,[('baracode_cmc','=', product_barcode)], context=None)
            if not product:
                raise osv.except_osv(_('Error!'), _('Can\'t find any product with this barcode.'))
            #_logger.info("PRODUCT : %s", product[0])
            product_id=product[0]
            #self.onchange_createline(cr, uid, ids, location_id=False, product_id=False, uom_id=False, package_id=False, prod_lot_id=False, partner_id=False, company_id=False, context=None)
            return {'value': {'product_id': product[0]}}
        
    def product_id_change(self, cr, uid, ids,pricelist, product,qty=0,uom=False,qty_uos=0,uos=False,name='',partner_id=False,lang=False,
                          update_tax=True,date_order=False,packaging=False,fiscal_position=False,flag=False, context=None):
        """
        check product if event type
        """
        res = super(sale_order_line,self).product_id_change(cr, uid, ids, pricelist, product, qty=qty, uom=uom, qty_uos=qty_uos, uos=uos, name=name, partner_id=partner_id, lang=lang, update_tax=update_tax, date_order=date_order, packaging=packaging, fiscal_position=fiscal_position, flag=flag, context=context)
        
        if product and not 'baracode_cmc' in res['value']:
            product = self.pool.get('product.product').browse(cr, uid,product, context=None).baracode_cmc
            res['value']['product_barcode'] = product
        #_logger.info('Partner: %s', partners)
        
        #res['value']['is_group'] = True
        
        return res
        
    