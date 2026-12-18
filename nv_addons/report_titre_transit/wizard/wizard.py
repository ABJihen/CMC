# -*- coding: utf-8 -*-
from datetime import datetime
from openerp import models, fields, api
from openerp.tools.translate import _
import logging
_logger = logging.getLogger(__name__)

class SuiviTitre(models.TransientModel):
    _name = 'suivi.titre.wizard'

    date_from = fields.Date(string="Date de debut", required=True)
    date_to = fields.Date(string="Date de fin", required=True)

    @api.multi
    def action_suivi_titre(self):
        domain = []
        if (self.date_from):
            domain.append(('date','>=',self.date_from))
        if (self.date_to):
            domain.append(('date','<=',self.date_to))            
        #_logger.info('DOMAIN : %s',domain)                      
        return {
            'name': _('Suivi Titre'),
            'view_type': 'form',
            'view_mode': 'tree',
            'res_model':'report.suivi.titre',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'target': 'menu',
            'view_id': False,
            'search_view_id': False,
        }
