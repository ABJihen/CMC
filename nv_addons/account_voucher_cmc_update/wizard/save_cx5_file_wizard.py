# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models, fields, api, exceptions, _

import logging

_logger = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time


class save_cx5_file_wizard(models.Model):
    _name = "save.cx5.file.wizard"
    _desciption = "save.cx5.file.wizard"

    attachment_id = fields.Many2one("ir.attachment",string="Attachment")
    datas = fields.Binary(related="attachment_id.datas",string="Attachment")
    datas_fname = fields.Char(related="attachment_id.datas_fname",string="File Name")
    
      
    