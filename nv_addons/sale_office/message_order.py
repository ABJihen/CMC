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
from openerp.tools import html2plaintext
reload(sys)
sys.setdefaultencoding("utf-8")
import logging
from openerp import exceptions
logging.basicConfig(level=logging.exception)
_logger = logging.getLogger(__name__)



class message_order(models.Model):
    _name="message.order"
    _inherit="mail.thread"
    _description="Recept SO Mail"
    
    date=fields.Date('Date' ,default=fields.Date.today())
    name = fields.Char('Name')
    subject = fields.Char('Subject')
    description = fields.Text('Description')
    email_from = fields.Char('From')
    email_cc = fields.Char('CC')
    user_id = fields.Char('User')
    partner_id = fields.Many2one('res.partner', string='Sender')
    office_id=fields.Many2one('sale.office.order', 'Saisie CMD')
     
    state = fields.Selection([
    ('received','Received'),
    ('confirmed', 'Treated'),
    ('cancel','Cancel')], default='received')
    
    
    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].get('seq.message.order')
       
        res=super(message_order, self).create(vals)
        
        return res
    #.do_produce()
    
    
    
    @api.multi
    def action_cancel(self):
        self.state = 'cancel'
    
    
    
    @api.multi
    def action_done(self):
        view = self.env.ref('sale_office.mail_office_order_wizard_form_view')
        wiz = self.env['mail.to.office.order.wizard'].create({'partner_id': self.partner_id and self.partner_id.id or '',
                                                              'message_id':self.id
                                                            })
        #_logger.info("wiz: %s", wiz)
        # TDE FIXME: a return in a loop, what a good idea. Really.
        domain=[('res_model', '=','message.order'),('res_id', '=',self.id)]
        res=self.env['ir.attachment'].search(domain)
        #_logger.info("ATTACH: %s", res)
        #attachments=[]
        if  res:
            for r in res:
                copy=r.copy()               
                copy.update({'res_id':wiz.id,
                             'res_model':'mail.to.office.order.wizard',
                             'name':copy.name.replace(' (copie)', '')                            
                            })
                #_logger.info("ATTACH: %s", copy)
        
        return {
            'name': _('Create Saisie CMD'),
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'mail.to.office.order.wizard',
            'views': [(view.id, 'form')],
            'view_id': view.id,
            'target': 'new',
            'res_id': wiz.id,
            'context': self.env.context,
        }
        #self.state = 'confirmed'
        
        
        
    
    # -------------------------------------------------------
    # Mail gateway
    # -------------------------------------------------------

    @api.model
    def message_new(self, msg, custom_values=None):
        _logger.info('MSG :%s', msg.get('author_id'))
        if custom_values is None:
            custom_values = {}
        desc = html2plaintext(msg.get('body')) if msg.get('body') else ''
        defaults = {
            'subject': msg.get('subject') or _("No Subject"),
            'description': desc,
            'email_from': msg.get('from'),
            'email_cc': msg.get('cc'),
            'user_id': False,
            'partner_id': msg.get('author_id', False),
        }
        defaults.update(custom_values)
        return super(message_order, self).message_new(msg, custom_values=defaults)
    
   
    