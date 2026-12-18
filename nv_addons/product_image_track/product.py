# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys
reload(sys)
sys.setdefaultencoding("utf-8")
import logging
logging.basicConfig(level=logging.exception)
logger = logging.getLogger(__name__)


class product_template(models.Model):
    _inherit = "product.template"

    @api.multi
    def write(self, vals):
        if 'image' in vals:
            self.message_post("Mise à jour photo.")
        return super(product_template, self).write(vals)