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

class res_partner_bank(osv.osv):
    _inherit = "res.partner.bank"
    
    rib=fields.Char('Invoice account number')
    

class res_partner(models.Model):
    _inherit = ['res.partner']
          
    
    @api.one
    @api.depends('bank_domicilation_id','resident_bank_id') 
    def _get_bank_rib(self):
        if self.resident=='N' and self.bank_domicilation_id:
            
            bank_account = self.env['res.partner.bank'].search([('bank', '=', self.bank_domicilation_id.id),('partner_id','=',self.company_id.id),('currency_id.name','=','EUR')])
            if bank_account:
                self.rib_domiciliation=bank_account.rib
        if self.resident=='R' and  self.resident_bank_id:
            bank_account = self.env['res.partner.bank'].search([('bank', '=', self.resident_bank_id.id),('partner_id','=',self.company_id.id),('currency_id','=',False)])
            _logger.info('bank %s',  bank_account)
            if bank_account:      
                self.rib_domiciliation=bank_account.rib
        
    
    rib_domiciliation=fields.Char('Rib Domiciliation', compute='_get_bank_rib')
    
    '''bank_domicilation_id
    resident_bank_id'''
    