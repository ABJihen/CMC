# -*- coding: utf-8 -*-
import time
from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp.osv import osv
import logging
_logger = logging.getLogger(__name__)





class account_voucher(models.Model):
    _inherit = ['account.voucher'] 
    
    @api.multi
    def _have_attachment(self):
        for rec in self:
            attach=False
            if len(rec.attachment_id)>0:
                #_logger.info('rec: %s',rec.attachment_id) 
                attach=True       
            rec.attach=attach
            
            
            
    @api.onchange('attachment_id')
    def force_one_selection(self):
        """Force the user to select only one record"""
        if self.attachment_id and len(self.attachment_id) > 1:
            # user has added a new record
            raise osv.except_osv(_('Error'),_('You cannot add more than one file.'))
            # and you can return a warning here to tell the user that he should not select more than 
            # one record
    
    @api.multi
    def _get_titres(self):
        for rec in self:
            titre=''
            #_logger.info('rec: %s',rec) 
            for cr in rec.line_cr_ids:
                if cr.amount > 0 and cr.state=='posted' and cr.transit_titre_id:
                    if titre == '':
                        titre=cr.transit_titre_id.name
                    else:
                        if str(cr.transit_titre_id.name) not in str(titre):
                            titre = str(titre) +', '+ str(cr.transit_titre_id.name)
            #_logger.info('message: %s',titre)                     
            rec.titre=titre
            
    @api.multi
    def save_cx5(self):
        #_logger.info('message') 
        if len(self.attachment_id) > 0:
            view = self.env.ref('account_voucher_cmc_update.view_save_cx5_file_wizard')
            wiz = self.env['save.cx5.file.wizard'].create({'attachment_id': self.attachment_id.id})
            # TDE FIXME: a return in a loop, what a good idea. Really.
            return {
                'name': _('Save File'),
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'save.cx5.file.wizard',
                'views': [(view.id, 'form')],
                'view_id': view.id,
                'target': 'new',
                'res_id': wiz.id,
                'context': self.env.context,
            }
        else:
            raise except_orm(_('Warning'), _('No file saved.'))
    
    
    resident = resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], related='partner_id.resident', string='Resident', select=True,  readonly=True)
    titre = fields.Char('Titres', compute='_get_titres')
    attachment_id = fields.Many2many("ir.attachment","rel_voucher_attachment","voucher_id","attachment_id",string="CX5 File",)
    sequence = fields.Integer(default=2,string="Sequence")
    attach = fields.Boolean(compute='_have_attachment',string="Have Attachment")
    
    @api.model
    def create(self, vals):          
        res=super(account_voucher, self).create(vals)                
        res.write({'sequence': 1})
        return res
    
    @api.one
    def proforma_voucher(self):
        test_titre = self.env['ir.config_parameter'].get_param('test_payment_titre')
        if test_titre and test_titre=='True':
            if self.type=='receipt' and self.resident=='N':
                for cr in self.line_cr_ids:
                    if cr.amount > 0 and cr.move_line_id:
                        inv=self.env['account.invoice'].search([('move_id','=',cr.move_line_id.move_id.id)])
                        if inv and not cr.transit_titre_id:
                            raise except_orm(_('Error'), _('You cannot post a payment with line not containing titre.'))
        return super(account_voucher, self).proforma_voucher()

