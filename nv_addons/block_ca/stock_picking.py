# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _
from openerp.osv import expression,osv
import logging
_log = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time


class stock_picking(models.Model):
    _inherit = "stock.picking"

    over_ca = fields.Boolean(string='Allow CA?', required=False, track_visibility='onchange')
    
 
    @api.multi    
    def action_autoriser_ca(self):
        """ Changes picking state to assigned.
        @return: True
        """
        pick_montant=self.company_id.sale_price_currency_id.compute_sale_conversion( self.amount_total,self.company_id.currency_id)
        self.write({'over_ca': True})
        if ((self.partner_id.credit + pick_montant) > self.partner_id.credit_limit) or self.partner_id.blocked == True:
                self.write({'over_credit': True})
        return True
    
    @api.multi        
    def check_limit(self):
        res=super(stock_picking, self).check_limit() 
        if self.partner_id.ca_blocked == True and not self.over_ca:
            raise except_orm(_('Partner CA blocked!'), _('Can not confirm picking move,  !\nCheck with the director !'))
        return res


       
                 
 