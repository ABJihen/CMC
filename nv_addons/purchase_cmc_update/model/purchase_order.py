# -*- coding: utf-8 -*-
import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _

from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys
import logging
_logger = logging.getLogger(__name__)

     

    

class purchase_order(models.Model):
    _inherit = ['purchase.order']
    
    @api.model
    def create(self, vals):   
        res=super(purchase_order, self).create(vals)   
        srv = self.env['ir.config_parameter'].get_param('group_name').encode('ascii')
        partner_isForeign=res.partner_id.isForeign()
        partner_name=res.partner_id.name
        _logger.info('PURCHASE REQUEST %s', res)
        partners = srv.split(',')
        if partner_name not in partners and partner_isForeign:
            '''send_mail'''
            res.send_request_mail(res.name, res.partner_id.name, 
                                            res.amount_total, res.currency_id.symbol, 
                                            res.create_uid.name)
        res.write({'is_created': True})
        return res
        
    def purchase_before_confirm(self, cr, uid, ids, context=None):
        
        srv = self.pool.get('ir.config_parameter').get_param(cr, uid, 'group_name').encode('ascii')
        partners = srv.split(',')
        is_Foreign = self.pool.get('ir.config_parameter').get_param(cr, uid, 'is_Foreign')
        
        for id in ids:
            purchase_order=self.pool.get('purchase.order').browse(cr, uid, id, context=None)
            partner_isForeign=purchase_order.partner_id.isForeign()
            partner_name=purchase_order.partner_id.name
            
            if is_Foreign == 'test':
                if partner_name not in partners and not partner_isForeign:
                    flag=self.pool.get('res.users').has_group(cr, uid,'purchase_cmc_update.group_purchase') 
                    if not flag:
                        raise osv.except_osv(_('Error!'),_('You cannot confirm a purchase order.'))
                '''if partner_name not in partners and partner_isForeign:
                    #send_mail
                    purchase_order.send_request_mail(purchase_order.name, purchase_order.partner_id.name, 
                                                     purchase_order.amount_total, purchase_order.currency_id.symbol, 
                                                     purchase_order.create_uid.name)'''
            else:
                if partner_name not in partners:
                    flag=self.pool.get('res.users').has_group(cr, uid,'purchase_cmc_update.group_purchase') 
                    if not flag:
                        raise osv.except_osv(_('Error!'),_('You cannot confirm a purchase order.'))  
            
            self.pool.get('purchase.order').signal_workflow(cr, uid, ids, 'purchase_confirm' ) 
       
        
        
    
    def purchase_before_approve(self, cr, uid, ids, context=None):
        
        srv = self.pool.get('ir.config_parameter').get_param(cr, uid, 'group_name').encode('ascii')
        partners = srv.split(',')
        is_Foreign = self.pool.get('ir.config_parameter').get_param(cr, uid, 'is_Foreign')
        
        for id in ids:
            purchase_order=self.pool.get('purchase.order').browse(cr, uid, id, context=None)
            partner_isForeign=purchase_order.partner_id.isForeign()
            partner_name=purchase_order.partner_id.name
            
            if is_Foreign == 'test':
                if partner_name not in partners and not partner_isForeign:
                    flag=self.pool.get('res.users').has_group(cr, uid,'purchase_cmc_update.group_purchase') 
                    if not flag:
                        raise osv.except_osv(_('Error!'),_('You cannot approve a purchase order.'))
            else:
                if partner_name not in partners:
                    flag=self.pool.get('res.users').has_group(cr, uid,'purchase_cmc_update.group_purchase') 
                    if not flag:
                        raise osv.except_osv(_('Error!'),_('You cannot approve a purchase order.'))  
            
            self.pool.get('purchase.order').signal_workflow(cr, uid, ids, 'purchase_approve' ) 
            
    def send_request_mail(self, order, supplier, amount, currency, user):
        #env = api.Environment(self._cr, 1, {}) 
        parameter_obj = self.env['ir.config_parameter']
        param_email_to = parameter_obj.get_param('purchase_request_alert_email_to')  
        param_email_cc = parameter_obj.get_param('purchase_request_alert_email_cc')       
        send_email = self.env.ref('purchase_cmc_update.purchase_request_mail_template')
        _logger.info('3')
        company_id = self.env['res.company']._company_default_get()
        _logger.info('company_id %s', company_id)
        if company_id:
            company = self.env['res.company'].browse(company_id)
            #_logger.info('company %s', company)
            company_name = company.name
        #_logger.info('4')        
        
        email_context = {
            'email_to': param_email_to or '',
            'email_cc': param_email_cc or '',
            'purchase_name': order,
            'user':user,
            'supplier': supplier,
            'amount': amount,
            'currency': currency,
            'company_name': company_name,
                        
        }

        if send_email:
            #send_email.email_to=param_email_to
            #send_email.send_mail(self.id, email_values=email_context, force_send=True)
            send_email.with_context(email_context).send_mail(self.id, force_send=True, raise_exception=True)
            message = _("Demande Achat envoye par mail a: %s") % (param_email_to)
            self.message_post(body=message)
        return True