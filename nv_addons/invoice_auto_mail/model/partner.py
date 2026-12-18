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

     

    

class res_partner(models.Model):
    _inherit = ['res.partner']
          
    
    email_facturation=fields.Char('Email facturation')
    