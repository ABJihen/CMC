import time
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from openerp.osv import fields, osv, orm
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)

from lxml import etree
from openerp.osv.orm import setup_modifiers

class res_partner(orm.Model):
    _inherit = "res.partner"
    
    def fields_view_get(self, cr, uid, view_id=None, view_type=False, context=None, toolbar=False, submenu=False):
        parameter_obj = self.pool.get('ir.config_parameter')
        param_group = parameter_obj.get_param(cr, uid, 'partner_min_edit')
        #_logger.info('param_group: %s', param_group)
        
        if param_group:
            if context is None:
                context = {}
            res = super(res_partner, self).fields_view_get(cr, uid, view_id=view_id, view_type=view_type, context=context, toolbar=toolbar, submenu=submenu)
            if view_type == 'form' and self.pool.get('res.users').has_group(cr, uid, param_group):
                doc = etree.XML(res['arch'])
                method_nodes = doc.xpath("//field")
                for node in method_nodes:
                    node.set('readonly', "1")
                    if node.get('name', False) and node.get('name', False) not in ['email','bank_domicilation_id']:  #Add fields to skip readonly
                        setup_modifiers(node, res['fields'][node.get('name', False)])
                res['arch'] = etree.tostring(doc)
            return res