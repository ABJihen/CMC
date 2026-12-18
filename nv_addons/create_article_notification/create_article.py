from openerp import models, fields, api, _
import logging
_logger = logging.getLogger(__name__)   

class product_template(models.Model):
    _inherit='product.template'
    
    
    @api.model
    def create(self, vals):
        res=super(product_template, self).create(vals)     
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_users = parameter_obj.get_param('alert_email_users_appro').encode('ascii')
        users = param_alert_email_users.split(',')
        _logger.info('RES: %s', self)

        if res and res.create_uid.email not in  users and res.type != 'service':
            param_alert_email_from = parameter_obj.get_param('alert_email_from')
            param_alert_email_to = parameter_obj.get_param('create_product_send_email_to')
            ir_mail_server=self.env['ir.mail_server']
            object = _("[Odoo %s] Notification de creation d'un article" ) % (str("CMC")) 
            message = _("Hello,")
            message += "\n\n"  
            message += _("L'article suivant est cree le %s par %s:") % (res.create_date, res.create_uid.display_name) 
            message += "\n\n"  
            message += _("        Reference interne: %s") % (res.default_code)
            message += "\n" 
            message += _("        Nom: %s") % (res.name)
            message += "\n"
            message += _("        Categorie: %s") % (res.categ_id.name) 
            message += "\n"
            message += _("        Classe: %s") % (res.classe.name) 
            message += "\n"
            message += _("        Marque: %s") % (res.product_brand_id.name) 
            message += "\n"
            message += _("        Prix de vente: %s") % (res.currency_list_price) 
            message += "\n"
                       
            msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_email_to], object, message,None,None,False)
            ir_mail_server.send_email(msg)
            
        return res
    
    '''@api.multi
    def write(self, vals):
        res=super(product_template, self).write(vals)
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_users = parameter_obj.get_param('alert_email_users_appro').encode('ascii')
        users = param_alert_email_users.split(',')
        _logger.info('SELF: %s', self)
        
        if self and self.write_uid.email not in  users and self.type != 'service':
            param_alert_email_from = parameter_obj.get_param('alert_email_from')
            param_alert_email_to = parameter_obj.get_param('create_product_send_email_to')
            ir_mail_server=self.env['ir.mail_server']
            object = _("[Odoo %s] Notification de modification d'un article" ) % (str("CMC")) 
            message = _("Hello,")
            message += "\n\n"  
            message += _("L'article suivant est modifie le %s par %s:") % (self.write_date, self.write_uid.display_name) 
            message += "\n\n"  
            message += _("        Reference interne: %s") % (self.default_code)
            message += "\n" 
            message += _("        Nom: %s") % (self.name)
            message += "\n"
            message += _("        Categorie: %s") % (self.categ_id.name) 
            message += "\n"
            message += _("        Classe: %s") % (self.classe.name) 
            message += "\n"
            message += _("        Marque: %s") % (self.product_brand_id.name) 
            message += "\n"
            message += _("        Prix de vente: %s") % (self.currency_list_price) 
            message += "\n"
                       
            msg = ir_mail_server.build_email(param_alert_email_from, [param_alert_email_to], object, message,None,None,False)
            ir_mail_server.send_email(msg)
            
        return res'''
        