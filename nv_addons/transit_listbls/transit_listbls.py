# -*- coding: utf-8 -*-

from datetime import datetime
from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp
import logging
_logger = logging.getLogger(__name__)
import time
# class transit_cmc(models.Model):
#     _name = 'transit_cmc.transit_cmc'

#     name = fields.Char()


class transit_listbls(models.TransientModel):

    _name = 'transit.listbls'

    date_from = fields.Date(string="Start Date",  default=time.strftime('%Y-01-01'))
    date_to = fields.Date(string="End Date",  default= time.strftime('%Y-12-31'))
    partner_id = fields.Many2one("res.partner", string='Client', required=False)
    state_id = fields.Many2one("res.country.state", string='Region')
    resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], string = 'Resident')
        
    @api.v7
    def check_report_listbls(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        #_logger.info("form: %s", self.read(cr, uid, ids, ['date_from','date_to','partner_id'], context=context))
        #_logger.info("form: %s", self.read(cr, uid, ids, ['date_from','date_to','partner_id'], context=context)[0])
        data['form'] = self.read(cr, uid, ids, ['date_from','date_to','partner_id', 'state_id', 'resident'], context=context)[0]
        used_context = self._build_contexts_listbls(cr, uid, ids, data, context=context)
        #data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report_listbls(cr, uid, ids, data, context=context)
    
    @api.v7
    def check_report_listbls_state(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        data = {}
        data['ids'] = context.get('active_ids', [])
        data['model'] = context.get('active_model', 'ir.ui.menu')
        #_logger.info("form: %s", self.read(cr, uid, ids, ['date_from','date_to','partner_id'], context=context))
        #_logger.info("form: %s", self.read(cr, uid, ids, ['date_from','date_to','partner_id'], context=context)[0])
        data['form'] = self.read(cr, uid, ids, ['date_from','date_to','partner_id', 'state_id', 'resident'], context=context)[0]
        used_context = self._build_contexts_listbls(cr, uid, ids, data, context=context)
        #data['form']['used_context'] = dict(used_context, lang=context.get('lang', 'en_US'))
        return self._print_report_listbls_states(cr, uid, ids, data, context=context)
    
    @api.v7
    def _build_contexts_listbls(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        result = {}
        result['date_from'] = 'date_from' in data['form'] and data['form']['date_from'] or False
        result['date_to'] = 'date_to' in data['form'] and data['form']['date_to'] or False
        result['partner_id'] = 'partner_id' in data['form'] and data['form']['partner_id'] or False
        result['state_id'] = 'state_id' in data['form'] and data['form']['state_id'] or False
        result['resident'] = 'resident' in data['form'] and data['form']['resident'] or False
        return result

    @api.v7
    def _print_report_listbls(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to','partner_id', 'state_id', 'resident'])[0])
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'transit_listbls.report_listbls',
            'datas': data,
        }

    @api.v7
    def _print_report_listbls_states(self, cr, uid, ids, data, context=None):
        if context is None:
            context = {}
        data['form'].update(self.read(cr, uid, ids, ['date_from','date_to','partner_id', 'state_id', 'resident'])[0])
        return {
            'type': 'ir.actions.report.xml',
            'report_name': 'transit_listbls.report_listbls_states',
            'datas': data,
        }
    