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

     

    

class account_voucher(models.Model):
    _inherit = ['account_voucher']
       
    
    
    @api.multi
    @api.depends('date_due','journal_id')
    def _get_date_due_view(self):
        #_logger.info('OUTPUT :%s','TXT')
        return True
    
    date_due_view=fields.Date(compute='_get_date_due_view', string='Date Due') 
    view_date=fields.Boolean(compute='_get_date_due_view', string='View Date Due')
    