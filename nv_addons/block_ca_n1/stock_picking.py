# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _
from openerp.osv import expression,osv
import logging
from Tkconstants import FIRST
_log = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time
from datetime import date
from dateutil.relativedelta import relativedelta


class stock_picking(models.Model):
    _inherit = "stock.picking"

    over_ca_n1 = fields.Boolean(string='Allow CA N-1?', required=False, track_visibility='onchange')
    
 
    @api.multi    
    def action_autoriser_ca_n1(self):
        """ Changes picking state to assigned.
        @return: True
        """
        pick_montant=self.company_id.sale_price_currency_id.compute_sale_conversion( self.amount_total,self.company_id.currency_id)
        self.write({'over_ca_n1': True})
        if ((self.partner_id.credit + pick_montant) > self.partner_id.credit_limit) or self.partner_id.blocked == True:
                self.write({'over_credit': True})
        return True
    
    @api.multi        
    def check_limit(self):
        parameter_obj = self.env['ir.config_parameter']
        percentage = float(parameter_obj.get_param('block_n-1_percentage'))
        test_intergroupe = parameter_obj.get_param('block_n-1_test_intergroupe')
        res=super(stock_picking, self).check_limit() 
        #_log.info("percentage %s", percentage)
        if self.picking_type_id.code =='outgoing' and ('return' not in self.name  or  'retour' not in self.name) and self.over_ca_n1 == False:
            if (test_intergroupe=='Test' and self.partner_id.belong_group==True) or self.partner_id.belong_group==False:
                ca=0
                cr=self.partner_id.credit
                       
                last= date.today().replace(day=1)
                first=last + relativedelta(months=-12)
                
                turnover=self.env['report.month.turnover'].search([('partner_id','=',  self.partner_id.id),('date','>=', first),('date','<', last)])
                if turnover:
                    for line in turnover:
                        ca+= line.cc_turnover
                #_log.info("FIRST %s", first)
                #_log.info("LAST %s", last)
                #_log.info("CREDIT %s", cr)
                #_log.info("CA %s", ca)
                #_log.info("PERSONTAGE %s", (cr*100)/ca)
                if ca > 0:
                    pers= (cr*100)/ca
                    if pers >= percentage:
                        raise except_orm(_('Partner CA-1 blocked!'), _('Can not confirm picking move,  !\nCheck with the director !'))
                if cr > 0 and ca==0:
                    raise except_orm(_('Partner CA-1 blocked!'), _('Can not confirm picking move,  !\nCheck with the director !'))
                #if self.partner_id.ca_blocked == True and not self.over_ca_n1:
        #raise except_orm(_('Partner CA blocked!'), _('Can not confirm picking move,  !\nCheck with the director !'))
        return res
            

       
                 
 