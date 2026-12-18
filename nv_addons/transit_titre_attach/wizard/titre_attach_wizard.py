# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models, fields, api, exceptions, _

import logging

_logger = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time




class titre_attach_save_wizard(models.Model):
    _name = "titre.attach.save.wizard"
    _desciption = "titre.attach.save.wizard"

    cx5_attachment_id = fields.Many2one("ir.attachment",string="CX5 File")
    cx5_datas = fields.Binary(related="cx5_attachment_id.datas",string="CX5 File")
    cx5_datas_fname = fields.Char(related="cx5_attachment_id.datas_fname",string="File Name")
    
    vert_attachment_id = fields.Many2one("ir.attachment",string="Vert File")
    vert_datas = fields.Binary(related="vert_attachment_id.datas",string="Vert File")
    vert_datas_fname = fields.Char(related="vert_attachment_id.datas_fname",string="File Name")
    
    titre_attachment_id = fields.Many2one("ir.attachment",string="Titre File")
    titre_datas = fields.Binary(related="titre_attachment_id.datas",string="Titre File")
    titre_datas_fname = fields.Char(related="titre_attachment_id.datas_fname",string="File Name")
    
    declaration_attachment_id = fields.Many2one("ir.attachment",string="Declaration File")
    declaration_datas = fields.Binary(related="declaration_attachment_id.datas",string="Declaration File")
    declaration_datas_fname = fields.Char(related="declaration_attachment_id.datas_fname",string="File Name")