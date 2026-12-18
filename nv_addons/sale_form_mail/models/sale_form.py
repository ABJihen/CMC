import time
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)



class sale_form(models.Model):
    _name = "sale.order.line"
    _inherit = ["sale.order.line","mail.thread"]
    
    
    mark_so_as_sent=fields.Boolean(String="sent", default=False, track_visibility='onchange')
    lotss = fields.Text(string='N Serie')
    
    
    @api.one
    def _get_cost_margin(self):
        if(self.product_cost_price>0):
            self.cost_margin=((self.cc_sale_price-self.product_cost_price)/self.product_cost_price)*100
            #_logger.info('cost_margin: %s ', self.cost_margin)
    
    
    @api.one
    def _get_margin(self):
        if(self.cc_sale_price>0):
            self.margin=((self.cc_sale_price-self.product_cost_price)/self.cc_sale_price)*100
            #_logger.info('margin: %s ', self.margin)
    
    
    
    @api.multi
    def send_by_mail(self):
        parameter_obj = self.env['ir.config_parameter']
        param_email_to = parameter_obj.get_param('sale_order_line_alert_email_to')       
        send_email = self.env.ref('sale_form_mail.sale_order_line_send_email')
        categ_serial_required = parameter_obj.get_param('categ_serial_required').split(',')
        
        #raise except_orm(_(' '), _(message_cost_price))
        category=self.product_id.categ_id.name
        #if category in categ_serial_required and len(self.serial_number_ids)<=0:
            #_logger.info('TEST SERIAL: %s ', category)
            #_logger.info('TEST SERIAL: %s ', len(self.serial_number_ids))
            #message = _("Any product with the category %s must have a serial number.") % (category)                                        
            #raise except_orm(_('Error'), message)
        classe=self.product_id.classe.id
        partner=self.order_partner_id.id
        resident=self.order_partner_id.resident
        if resident=='R':
            resident='Resident'
        else:
            resident='Non Resident'
        insured=self.order_partner_id.insured
        if insured=='O':
            insured='Assure'
        else: 
            if insured=='N':
                insured='Non Assure'
            else:
                if insured=='S':
                    insured='Suspendu'
                else:
                    insured='Refus'
                
        salesman_id=self.env['partner.categ.rel'].search([('partner_id','=',partner), ('categ_id','=',classe)],limit=1)
        if salesman_id:
            salesman=self.env['res.partner'].search([('id','=',salesman_id.salesman_id.id)],limit=1)
            
        #_logger.info('salesman: %s ', salesman)
        #_logger.info('salesman: %s ', salesman.email)
        email_context = {
            'email_to': param_email_to,
            'partner_id': False,
            'resident':resident and resident or '',
            'insured':insured and insured or '',
            'email_cc': salesman and salesman.email or ''
        }
        
        if send_email:
            send_email.email_to=param_email_to
            #send_email.send_mail(self.id, email_values=email_context, force_send=True)
            send_email.with_context(email_context).send_mail(self.id, force_send=True, raise_exception=True)
            self.mark_so_as_sent=True
            #_logger.info('send_email: %s ', send_email)
            message = _("Fiche de vente envoye par mail a: %s") % (param_email_to)
            self.message_post(body=message)
            '''(",".join(["<a href=# data-oe-model=purchase.order data-oe-id="+str(order.id)+">"+order.name+"</a>" for order in purchase]))'''
            
            
        '''warning = {} 
        warning_msgs += _("Not enough stock ! : ") + warn_msg + "\n\n"               
        if warning_msgs:
                warning = {
                           'title': _('Configuration Error!'),
                           'message' : warning_msgs
                        }
        res.update({'warning': warning})
        return res'''



