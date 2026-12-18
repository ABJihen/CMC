# -*- coding: utf-8 -*-

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp
from openerp.osv import osv
import time
import platform
import base64
import logging
_logger = logging.getLogger(__name__)

# class transit_cmc(models.Model):
#     _name = 'transit_cmc.transit_cmc'

#     name = fields.Char()

class ir_attachment(models.Model):
    _inherit = "ir.attachment"

    office_id = fields.Integer(string='Office', compute="_get_invoice_id", store=True)

    @api.multi
    @api.depends('res_model', 'res_id')
    def _get_invoice_id(self):
        for record in self:
            record.office_id = record.res_id if record.res_model == 'mail.to.office.order.wizard' else None

    
'''class mail_to_office_order_ir_attachment(models.Model):
    _name = 'mail.to.office.order.ir.attachment'

    attach_id = fields.Integer(string='Office')
    data_file = fields.Binary(string="Associed File", required=True)
    filename=fields.Char('Filename')
''' 

class mail_to_office_order_wizard(models.TransientModel):
    _name = 'mail.to.office.order.wizard'
    _description = 'mail_to_office_order_wizard'
    
        
    
    order_date = fields.Date("Order date", default=fields.Date.today())
    partner_id = fields.Many2one('res.partner',string='Partner')
    product_number = fields.Char(string="Product count")
    #attachment_ids = fields.One2many('mail.to.office.order.ir.attachment', 'attach_id', string="Attachments")
    attachment_ids= fields.One2many('ir.attachment', 'office_id', 'Attachments')
    message_id= fields.Integer("Message")

    @api.multi
    def create_CMD(self):
        _logger.info("WIZ: %s", self)
        parameter_obj = self.env['ir.config_parameter']
        filestore = parameter_obj.get_param('filestore_loc')
        if len(self.attachment_ids) > 1:            
            raise osv.except_osv(_('Error'), _("You must attach one file only !"))            
        else:
            if len(self.attachment_ids) == 0:
                raise osv.except_osv(_('Error'), _("You must attach the BC file !"))
            else:
                store_fname=self.attachment_ids[0].store_fname
                datas_fname=self.attachment_ids[0].datas_fname
                #_logger.info("store_fname: %s", self.attachment_ids[0].store_fname)
                #_logger.info("datas_fname: %s", self.attachment_ids[0].datas_fname)
                vals={}
                if platform.system()=='Windows':
                    directory=store_fname.replace('/', '\\\\')                    
                    #_logger.info("directory: %s", directory)
                    #_logger.info("directory: %s", filestore+directory)
                
                filee = open(filestore+directory, "rb")
                out = filee.read()       
                filee.close()      
                
                vals['order_date']=self.order_date
                vals['partner_id']=self.partner_id.id
                vals['product_number']=self.product_number
                vals['data_file']= base64.b64encode(out)       
                vals['filename']=datas_fname
                res=self.env['sale.office.order'].create(vals)
                msg=self.env['message.order'].search([('id', '=',self.message_id)])
                _logger.info("msg: %s", msg)
                msg.state='confirmed'
                msg.office_id=res.id
            
        
            #update destination in operation
            
            
    @api.model
    def vacuum_attachments(self):
        attachments = self.env['ir.attachment'].search([('res_model','=', 'mail.to.office.order.wizard')]).unlink()
        
        
        