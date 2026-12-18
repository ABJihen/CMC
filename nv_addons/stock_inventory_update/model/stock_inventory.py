# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _


import logging
_logger = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
from openerp.osv import osv
import time


class stock_inventory_line(models.Model):
    _name = "stock.inventory.line"
    _inherit = ["stock.inventory.line"]


    @api.one
    @api.onchange('signal', 'qty')
    def get_qty(self):
        if self.qty:
                      
            if self.signal=='+':
                self.product_qty+=self.qty
            if self.signal=='-':
                #_logger.info('self: %s',self.product_qty-self.qty) 
                if self.product_qty-self.qty >= 0:
                    self.product_qty-=self.qty
                else:
                    raise Warning(_('Error'), _('No negatif quantity allowed!'))
                
    #data_file = fields.Binary(string="Fichier", required=True)
    qty= fields.Float(string='quantity')
    signal= fields.Selection([('+','+'), ('-','-')], default='+', string='signal')
    
    


   
    

