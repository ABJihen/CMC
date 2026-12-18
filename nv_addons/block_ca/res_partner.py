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




class res_partner(models.Model):
    _inherit = "res.partner"
    
    ca_blocked = fields.Boolean(String='CA Blocked')

 
    



       
                 
 