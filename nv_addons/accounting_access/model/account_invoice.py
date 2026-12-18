# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _
from openerp.osv import expression,osv
import logging
_logger = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time


class account_invoice(models.Model):
    _inherit = "account.invoice"
    
    
    
    def invoice_validate(self):
        res=super(account_invoice, self).invoice_validate()
        if self.type in ('out_invoice','out_refund'):
            users_affected=[]
            affectations=self.env['partner.categ.rel'].search([('partner_id','=',self.partner_id.id)])
            if affectations:
                for affectation in affectations:
                    _logger.info('rec 0 :%s ',affectation.salesman_id)
                    _logger.info('rec 0 :%s ',affectation.salesman_id.user_ids.ids)
                    if affectation.salesman_id.user_ids.ids:
                        for user in affectation.salesman_id.user_ids.ids:
                            _logger.info('rec 1 :%s ',users_affected)  
                            if user not in users_affected:
                                users_affected.append(user)
                self.salesman_affect=users_affected
        return res

    '''@api.multi
    def _get_if_user_affected(self):  
        invoices=self.env['account.invoice'].search([('type','in',('out_invoice','out_refund'))])  
        if invoices:
            _logger.info('rec :%s ',len(invoices))  
            for invoice in  invoices: 
                if invoice.is_affected==True:
                    invoice.is_affected=False
                
        for rec in self:
            if rec.type in ('out_invoice','out_refund'):
                users_affected=[]
                if not self.env.user.partner_id.salesman:
                    if self.env.user.id not in users_affected:
                        users_affected.append(self.env.user.id)                    
                else:
                    affectations=self.env['partner.categ.rel'].search([('partner_id','=',rec.partner_id.id)])
                    if affectations:
                        for affectation in affectations:
                            if affectation.salesman_id.user_ids.ids:
                                for user in affectation.salesman_id.user_ids.ids:
                                    if user not in users_affected:
                                        users_affected.append(user)
                
                if users_affected and self.env.user.id in users_affected:
                    _logger.info('IS_AFFECTED 1 :%s - %s - %s',self.env.user.id, users_affected, rec.number)
                    rec.test_affect=True
    
    @api.multi
    @api.onchange('test_affect')
    def _get_user_affected(self):
        _logger.info('CHANGE :%s', self.test_affect)  
        
    is_affected = fields.Boolean(string='USER IS AFFECTED ?', default=False)'''
    salesman_affect = fields.Char(string='Salesman')
    
 
    

       
                 
 