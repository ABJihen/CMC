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
from openerp.api import multi
reload(sys)
sys.setdefaultencoding("utf-8")
import logging
logging.basicConfig(level=logging.exception)
_logger = logging.getLogger(__name__)
from openerp.tools.float_utils import float_round




class stock_picking(models.Model):
    _inherit = "stock.picking"
    
    bl_customs_number = fields.Char(string='BL Customs Number', size=256, copy=False, states={'done': [('readonly', False)]})
    
    
    _sql_constraints = [
    ('name_uniq', 'UNIQUE (bl_customs_number)', 'bl customs number must be unique !')
    ]
 
 
    '''@api.multi
    def write(self, vals):
        for picking_id in self:
            _logger.info("Picking 0:%s", picking_id.picking_type_code )
            if picking_id.picking_type_code == 'outgoing' and not picking_id.bl_customs_number:
                raise osv.except_osv(_('Error!'), _("No BL Customs Number declared."))
            if picking_id.picking_type_code=='incoming' and picking_id.internal_number == '/' and ('return' in picking_id.name  or  'retour' in picking_id.name) and not picking_id.bl_customs_number:
                raise osv.except_osv(_('Error!'), _("No BL Customs Number declared."))
        return super('stock.picking', self).write(vals)
  '''