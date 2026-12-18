# -*- coding: utf-8 -*-
# Copyright 2009-2017 Noviat.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from openerp import models, api, tools, fields, api, _
from openerp.osv import fields as fields2
from datetime import datetime
# from openerp.addons.report_xls.utils import _render

 
    
class res_partner(models.Model):
    _inherit = "res.partner"
    
    litigation_ids = fields.Many2many('ir.attachment', 
                                      'partner_attachment_rel', # Relation table name
                                      'partner_id',             # Current model ID
                                      'attachment_id',          # Target model ID
                                      string='Litigation')  
    
    