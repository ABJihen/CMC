#from openerp import models, exceptions,fields, osv, api, _
from openerp.osv import fields, osv
import logging

_logger = logging.getLogger(__name__)


'''class stock_config_settings(models.TransientModel):
    _inherit = 'stock.config.settings'
    
    accuse_bl = fields.Boolean(string="Envois accuse BL")
    
    @api.model
    def get_values(self):
        _logger.info("ACCUSE")
        res = super(stock_config_settings, self).get_values()
        parameter_obj = self.env['ir.config_parameter']
        param_envoie_accuse = parameter_obj.get_param('envoi_accuse_bl')
        res.update({
            'accuse_bl': param_envoie_accuse,
        })
            
    
        return res

    @api.one
    def set_values(self):
        res = super(stock_config_settings, self).set_values()
        parameter_obj = self.env['ir.config_parameter']
        parameter_obj.set_param('envoi_accuse_bl', self.accuse_bl)'''
        
class stock_config_settings(osv.osv_memory):
    _inherit = 'stock.config.settings'
    _columns = {
        'accuse_bl': fields.boolean('Envoie accuse BL'),
    }

    _defaults = {
        'accuse_bl': False,
    }

    def get_default_accuse_bl(self, cr, uid, fields, context=None):
        _logger.info("ACCUSE")
        parameter_obj = self.pool.get('ir.config_parameter')
        param_envoie_accuse = parameter_obj.get_param(cr, uid, 'envoi_accuse_bl')
        _logger.info("ACCUSE: %s", param_envoie_accuse)
        if param_envoie_accuse == "True":
            value=True
        elif param_envoie_accuse == "False":
            value=False
        return {'accuse_bl': value}

    def set_accuse_bl(self, cr, uid, ids, context=None):
        parameter_obj = self.pool.get('ir.config_parameter')
        config = self.browse(cr, uid, ids[0], context)
        _logger.info("ACCUSE: %s", config.accuse_bl)
        if config.accuse_bl== True:
            value="True"
        else:
            value="False"
        _logger.info("value: %s", value)
        #_logger.info("ACCUSE: %s", waiting)
        parameter_obj.set_param(cr, uid, 'envoi_accuse_bl',value)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

        