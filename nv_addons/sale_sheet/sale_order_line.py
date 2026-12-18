# -*- encoding: utf-8 -*-
import datetime
import logging

from openerp import fields, models, api, _
from openerp.exceptions import ValidationError
from openerp.exceptions import Warning
from openerp.osv import osv
from openerp.tools import float_compare
import openerp.addons.decimal_precision as dp


_logger = logging.getLogger(__name__)

# from openerp.tools import float_round
# models.TransientModel


    
    
class sale_order_line(models.Model):
    _name = "sale.order.line"
    _inherit = ["sale.order.line"]
    _description = "Fiche Vente"
    
    valid=fields.Boolean(String="Validate", default=False, track_visibility='onchange')
    
    @api.multi
    def validate(self):
        self.write({'valid': True})
        return True
    
    