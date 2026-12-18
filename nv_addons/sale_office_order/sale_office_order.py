# coding=utf-8
from openerp import api, tools, SUPERUSER_ID
from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _

import logging
_log = logging.getLogger(__name__)

import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time


class sale_office_order(models.Model):
    _name = "sale.office.order"
    _inherit = ["sale.office.order"]
    _order = 'order_number DESC'



    #data_file = fields.Binary(string="Fichier", required=True)
    #images= fields.Many2one(comodel_name="ir.attachment", string="Images", required=True)
    data_file = fields.Binary(string="Associed File", required=False)
    filename=fields.Char('Filename')



   
    

