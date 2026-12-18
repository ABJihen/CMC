# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models, fields, api, exceptions, _

import logging

_logger = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time




class titre_attach_wizard(models.Model):
    _name = "titre.attach.wizard"
    _desciption = "titre.attach.wizard"

    titre_id=fields.Many2one("transit.titre", string="Titre")
    attachment_id = fields.Many2one("ir.attachment",string="Attachment")
    datas = fields.Binary(string="Attachment")
    datas_fname = fields.Char(string="File Name")
    type= fields.Selection([
            ("cx5", "CX5"),
            ("titre", "Titre"),
            ("declaration", "Declaration"),
            ("vert", "Vert")], string="Type")
    
      
    @api.model
    def default_get(self, fields):
        ctx = self.env.context.copy()
        defaults = super(titre_attach_wizard, self).default_get(fields)
        defaults['titre_id'] = ctx.get('active_id')
        return defaults
    
    @api.one
    def attach_file(self, datas):
        #_logger.info('****** %s', self.type)
        #_logger.info('****** %s', self.titre_id.id)
        #_logger.info('****** %s', self.attachment_id)
        #_logger.info('****** %s', self.datas)
        #_logger.info('****** %s', self.datas_fname)
        search = [("id", "=", self.titre_id.id)]
        titres = self.env["transit.titre"].search(search, limit=1)
        
        
        for titre in titres:
            if self.type=='cx5':
                if titre.cx5_attachment_id:
                    for attach in titre.cx5_attachment_id:
                        attach.unlink()
                    titre.cx5_attachment_id=False                                      
                res_id = self.env["ir.attachment"].create(
                        {
                            "name": self.datas_fname,
                            "datas": self.datas,
                            "datas_fname": self.datas_fname,
                            "type": "binary",
                            "res_model": "transit.titre",
                            "titre_id":self.titre_id.id,
                            
                        }
                    )
                titre.cx5_attachment_id = [(4, res_id.id)]
                titre.cx5_file = True
            
            if self.type=='vert':
                if titre.vert_attachment_id:
                    for attach in titre.vert_attachment_id:
                        attach.unlink()
                    titre.vert_attachment_id=False                                      
                res_id = self.env["ir.attachment"].create(
                        {
                            "name": self.datas_fname,
                            "datas": self.datas,
                            "datas_fname": self.datas_fname,
                            "type": "binary",
                            "res_model": "transit.titre",
                            "titre_id":self.titre_id.id,
                            
                        }
                    )
                titre.vert_attachment_id = [(4, res_id.id)]
                titre.vert_file = True
            
            if self.type=='titre':
                if titre.titre_attachment_id:
                    for attach in titre.titre_attachment_id:
                        attach.unlink()
                    titre.titre_attachment_id=False                                      
                res_id = self.env["ir.attachment"].create(
                        {
                            "name": self.datas_fname,
                            "datas": self.datas,
                            "datas_fname": self.datas_fname,
                            "type": "binary",
                            "res_model": "transit.titre",
                            "titre_id":self.titre_id.id,
                            
                        }
                    )
                titre.titre_attachment_id = [(4, res_id.id)]
                titre.titre_file = True
            
            if self.type=='declaration':
                if titre.declaration_attachment_id:
                    for attach in titre.declaration_attachment_id:
                        attach.unlink()
                    titre.declaration_attachment_id=False                                      
                res_id = self.env["ir.attachment"].create(
                        {
                            "name": self.datas_fname,
                            "datas": self.datas,
                            "datas_fname": self.datas_fname,
                            "type": "binary",
                            "res_model": "transit.titre",
                            "titre_id":self.titre_id.id,
                            
                        }
                    )
                titre.declaration_attachment_id = [(4, res_id.id)]
                titre.declaration_file = True 
        return True