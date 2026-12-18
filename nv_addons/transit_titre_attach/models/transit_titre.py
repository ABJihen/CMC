from openerp import api, fields, models, _
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp.osv import osv
import datetime

import logging
_logger = logging.getLogger(__name__)


class ir_attachment(models.Model):
    _inherit = "ir.attachment"

    titre_id = fields.Integer(string="Titre", compute="_get_titre_id", store=True)
    

    @api.multi
    @api.depends("res_model", "res_id")
    def _get_titre_id(self):
        for record in self:
            record.titre_id = (
                record.res_id if record.res_model == "transit.titre" else None
            )
        
        
class transit_titre(models.Model):
    _name = 'transit.titre'
    _inherit =["transit.titre"]
    _order = 'domicilation_date DESC'
    
    
    
    cx5_attachment_id = fields.Many2many("ir.attachment","rel_titre_attachment_cx5","titre_id","attachment_id",string="CX5 File",)
    cx5_file=fields.Boolean(string="CX5", default=False)
    vert_attachment_id = fields.Many2many("ir.attachment","rel_titre_attachment_vert","titre_id","attachment_id",string="Bon Vert File",)
    vert_file=fields.Boolean(string="Bon Vert", default=False)
    titre_attachment_id = fields.Many2many("ir.attachment","rel_titre_attachment_titre","titre_id","attachment_id",string="Titre File",)
    titre_file=fields.Boolean(string="Titre", default=False)
    declaration_attachment_id = fields.Many2many("ir.attachment","rel_titre_attachment_decl","titre_id","attachment_id",string="Declaration File",)
    declaration_file=fields.Boolean(string="Declaration", default=False)
    
        
    @api.multi
    def attach(self):
            # TDE FIXME: a return in a loop, what a good idea. Really.
        return {
            'type': 'ir.actions.act_window',
            'name': _('Attach File'),
            'view_mode': 'form', 
            'target': 'new',
            'res_model': 'titre.attach.wizard',
            'context': {'titre': self.id} 
        }
        
        
    @api.multi
    def emp_system_save(self):
        if self.cx5_file or self.vert_file or self.titre_file or self.declaration_file:
            view = self.env.ref('transit_titre_attach.view_titre_attach_save_wizard')
            wiz = self.env['titre.attach.save.wizard'].create({'cx5_attachment_id': self.cx5_attachment_id.id,
                                                               'vert_attachment_id': self.vert_attachment_id.id,
                                                               'titre_attachment_id': self.titre_attachment_id.id,
                                                               'declaration_attachment_id': self.declaration_attachment_id.id})
            # TDE FIXME: a return in a loop, what a good idea. Really.
            return {
                'name': _('Save File'),
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'titre.attach.save.wizard',
                'views': [(view.id, 'form')],
                'view_id': view.id,
                'target': 'new',
                'res_id': wiz.id,
                'context': self.env.context,
            }
        else:
            raise except_orm(_('Warning!'), _('No file saved.'))