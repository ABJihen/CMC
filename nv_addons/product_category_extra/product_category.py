# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys
from datetime import date, timedelta
reload(sys)
sys.setdefaultencoding("utf-8")
import logging
logging.basicConfig(level=logging.exception)
_logger = logging.getLogger(__name__)
from openerp.tools.float_utils import float_round




class product_category(models.Model):
    _inherit = "product.category"
 
    code = fields.Char(string='Code Unique', copy=False, size=20,
                               default=lambda self: self.env['ir.sequence'].get('seq.number.codecateg'))
    
    @api.one
    @api.constrains('code')
    def _check_unique_code_cmc(self):
        product_exist = self.search([('code', '=', self.code)])
        if len(product_exist) > 1:
            raise ValueError(_("The code must be unique !"))
        
    