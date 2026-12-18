# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning

class stock_picking(models.Model):
    _inherit = "stock.picking"

    over_credit = fields.Boolean(string='Allow Over Credit?', required=False)

    @api.multi
    def block_check_limit(self):
        if not self.check_limit():
            raise except_orm(_('Credit Over Limits or partner blocked!'), _('Can not confirm picking move,  !\nCheck Partner Accounts or Credit Limits !'))
            return False 
        else:
            return True
     
    @api.multi        
    def check_limit(self):
        partner = self.partner_id
        pick_montant=self.company_id.sale_price_currency_id.compute_sale_conversion( self.amount_total,self.company_id.currency_id)
        if partner and self.picking_type_id.code =='outgoing' and self.state !='done' and ('return' not in self.name  or  'retour' not in self.name):
            if (self.over_credit or partner.over_credit):
                return True
            if ((partner.credit + pick_montant) > partner.credit_limit):
                return False
            if partner.blocked == True:
                return False
        return True
    
    @api.multi    
    def action_autoriser(self):
        """ Changes picking state to assigned.
        @return: True
        """
        if not self.check_limit():
            self.write({'over_credit': True})
        return True    

    @api.multi
    def force_assign(self):
        """ Changes picking state to assigned.
        @return: True
        """  
        self.block_check_limit()
        return super(stock_picking, self).force_assign()      
        
    @api.multi
    def action_assign(self):
        """ Changes picking state to assigned.
        @return: True
        """  
        self.block_check_limit()
        return super(stock_picking, self).action_assign()         
        